using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using Windows.Devices.Radios;
using Windows.Media.Control;

namespace GlasDesign;

/// Aktuelle Medienwiedergabe (Spotify, Browser, ...) ueber die Windows-Mediensteuerung.
internal sealed class MediaService
{
    private readonly Dispatcher _ui;
    private GlobalSystemMediaTransportControlsSessionManager? _mgr;
    private GlobalSystemMediaTransportControlsSession? _session;

    public string Title { get; private set; } = "";
    public string Artist { get; private set; } = "";
    public bool IsPlaying { get; private set; }
    public ImageSource? Cover { get; private set; }
    public bool HasSession => _session != null;

    public event Action? Changed;

    public MediaService(Dispatcher ui) => _ui = ui;

    public async Task InitAsync()
    {
        try
        {
            _mgr = await GlobalSystemMediaTransportControlsSessionManager.RequestAsync();
            _mgr.CurrentSessionChanged += (_, _) => _ = AttachAsync();
            await AttachAsync();
        }
        catch (Exception ex)
        {
            Log.Error("MediaService.Init", ex);
        }
    }

    private async Task AttachAsync()
    {
        try
        {
            if (_session != null)
            {
                _session.MediaPropertiesChanged -= OnProps;
                _session.PlaybackInfoChanged -= OnPlayback;
            }
            _session = _mgr?.GetCurrentSession();
            if (_session != null)
            {
                _session.MediaPropertiesChanged += OnProps;
                _session.PlaybackInfoChanged += OnPlayback;
            }
            await RefreshAsync();
        }
        catch (Exception ex)
        {
            Log.Error("MediaService.Attach", ex);
        }
    }

    private void OnProps(GlobalSystemMediaTransportControlsSession s, MediaPropertiesChangedEventArgs e) => _ = RefreshAsync();
    private void OnPlayback(GlobalSystemMediaTransportControlsSession s, PlaybackInfoChangedEventArgs e) => _ = RefreshAsync();

    private async Task RefreshAsync()
    {
        string title = "", artist = "";
        bool playing = false;
        ImageSource? cover = null;
        try
        {
            var s = _session;
            if (s != null)
            {
                var p = await s.TryGetMediaPropertiesAsync();
                title = p?.Title ?? "";
                artist = p?.Artist ?? "";
                playing = s.GetPlaybackInfo()?.PlaybackStatus == GlobalSystemMediaTransportControlsSessionPlaybackStatus.Playing;
                if (p?.Thumbnail != null)
                {
                    using var ras = await p.Thumbnail.OpenReadAsync();
                    using var net = ras.AsStream();
                    var ms = new MemoryStream();
                    await net.CopyToAsync(ms);
                    ms.Position = 0;
                    var bmp = new BitmapImage();
                    bmp.BeginInit();
                    bmp.CacheOption = BitmapCacheOption.OnLoad;
                    bmp.StreamSource = ms;
                    bmp.EndInit();
                    bmp.Freeze();
                    cover = bmp;
                }
            }
        }
        catch (Exception ex)
        {
            Log.Error("MediaService.Refresh", ex);
        }

        _ = _ui.BeginInvoke(() =>
        {
            Title = title;
            Artist = artist;
            IsPlaying = playing;
            Cover = cover;
            Changed?.Invoke();
        });
    }

    public async void PlayPause()
    {
        try { if (_session != null) await _session.TryTogglePlayPauseAsync(); } catch { }
    }

    public async void Next()
    {
        try { if (_session != null) await _session.TrySkipNextAsync(); } catch { }
    }

    public async void Previous()
    {
        try { if (_session != null) await _session.TrySkipPreviousAsync(); } catch { }
    }
}

/// WLAN- und Bluetooth-Funk ein-/ausschalten.
internal sealed class RadioService
{
    private Radio? _wifi;
    private Radio? _bt;

    public bool HasWifi => _wifi != null;
    public bool HasBluetooth => _bt != null;
    public bool WifiOn => _wifi?.State == RadioState.On;
    public bool BluetoothOn => _bt?.State == RadioState.On;

    public async Task InitAsync()
    {
        try
        {
            var access = await Radio.RequestAccessAsync();
            if (access != RadioAccessStatus.Allowed) return;
            foreach (var r in await Radio.GetRadiosAsync())
            {
                if (r.Kind == RadioKind.WiFi && _wifi == null) _wifi = r;
                if (r.Kind == RadioKind.Bluetooth && _bt == null) _bt = r;
            }
        }
        catch (Exception ex)
        {
            Log.Error("RadioService.Init", ex);
        }
    }

    public async Task SetWifiAsync(bool on)
    {
        try { if (_wifi != null) await _wifi.SetStateAsync(on ? RadioState.On : RadioState.Off); }
        catch (Exception ex) { Log.Error("WLAN", ex); }
    }

    public async Task SetBluetoothAsync(bool on)
    {
        try { if (_bt != null) await _bt.SetStateAsync(on ? RadioState.On : RadioState.Off); }
        catch (Exception ex) { Log.Error("Bluetooth", ex); }
    }
}
