using System.Net;
using System.Net.Http;
using System.Net.Sockets;

namespace GlasDesign;

/// Gemeinsame HTTP-Verbindung fuer Gemini und die Stimmen.
///  - Verbindungsaufbau IPv4 zuerst mit kurzer Zeitgrenze pro Adresse: Bei manchen Netzen haengt IPv6,
///    dann wartete .NET bis zu ~20 s, bevor es IPv4 probierte (-> "Gemini hat nicht rechtzeitig geantwortet").
///  - HTTP/2: parallele Anfragen laufen ueber eine Verbindung.
///  - Verbindungen bleiben laenger offen und koennen vorab aufgebaut werden (Warmup), das spart pro Anfrage Zeit.
internal static class NetHttp
{
    public static readonly HttpClient Client = Create();

    private static HttpClient Create()
    {
        var handler = new SocketsHttpHandler
        {
            ConnectTimeout = TimeSpan.FromSeconds(12),
            PooledConnectionIdleTimeout = TimeSpan.FromMinutes(5),
            PooledConnectionLifetime = TimeSpan.FromMinutes(20),
            EnableMultipleHttp2Connections = true,
            KeepAlivePingDelay = TimeSpan.FromSeconds(30),
            KeepAlivePingTimeout = TimeSpan.FromSeconds(10),
            KeepAlivePingPolicy = HttpKeepAlivePingPolicy.WithActiveRequests,
            AutomaticDecompression = DecompressionMethods.All,
            ConnectCallback = ConnectAsync,
        };
        return new HttpClient(handler)
        {
            Timeout = Timeout.InfiniteTimeSpan, // Zeitgrenzen setzen die Aufrufer selbst
            DefaultRequestVersion = HttpVersion.Version20,
            DefaultVersionPolicy = HttpVersionPolicy.RequestVersionOrLower,
        };
    }

    private static async ValueTask<Stream> ConnectAsync(SocketsHttpConnectionContext ctx, CancellationToken ct)
    {
        var host = ctx.DnsEndPoint.Host;
        var port = ctx.DnsEndPoint.Port;
        IPAddress[] addrs;
        if (IPAddress.TryParse(host, out var ip)) addrs = new[] { ip };
        else addrs = await Dns.GetHostAddressesAsync(host, ct);

        // IPv4 zuerst, dann IPv6 – jede Adresse hoechstens 4 s
        var ordered = addrs.Where(a => a.AddressFamily == AddressFamily.InterNetwork)
            .Concat(addrs.Where(a => a.AddressFamily == AddressFamily.InterNetworkV6)).ToList();
        Exception? last = null;
        foreach (var a in ordered)
        {
            var s = new Socket(a.AddressFamily, SocketType.Stream, ProtocolType.Tcp) { NoDelay = true };
            using var one = CancellationTokenSource.CreateLinkedTokenSource(ct);
            one.CancelAfter(TimeSpan.FromSeconds(4));
            try
            {
                await s.ConnectAsync(new IPEndPoint(a, port), one.Token);
                return new NetworkStream(s, ownsSocket: true);
            }
            catch (Exception ex) when (!ct.IsCancellationRequested)
            {
                last = ex;
                s.Dispose();
                Log.Write($"Netz: {host} über {a.AddressFamily} nicht erreichbar ({ex.GetType().Name}), probiere nächste Adresse");
            }
            catch
            {
                s.Dispose();
                throw;
            }
        }
        throw new HttpRequestException("Server nicht erreichbar: " + host, last);
    }

    private static DateTime _lastWarm = DateTime.MinValue;

    /// Baut die Verbindung zu Google schon auf, waehrend der Nutzer noch spricht.
    public static void Warmup()
    {
        if ((DateTime.Now - _lastWarm).TotalSeconds < 20) return;
        _lastWarm = DateTime.Now;
        _ = Task.Run(async () =>
        {
            try
            {
                using var cts = new CancellationTokenSource(TimeSpan.FromSeconds(10));
                using var req = new HttpRequestMessage(HttpMethod.Head, "https://generativelanguage.googleapis.com/");
                using var _ = await Client.SendAsync(req, cts.Token);
            }
            catch { }
        });
    }
}
