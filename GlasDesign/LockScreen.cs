using System.Globalization;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Effects;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

/// iOS-artiger "Sperrbildschirm" bei Inaktivitaet: grosse Uhr in der Mitte, darunter die laufende Musik.
/// Er sperrt den PC nicht wirklich – jede Maus- oder Tastatureingabe blendet ihn wieder aus.
internal sealed class LockScreenWindow : Window
{
    /// Nur fuer Testlaeufe: Musikkarte mit Beispieltitel zeigen, auch wenn nichts laeuft.
    public static bool DemoMedia;

    private readonly MediaService _media;
    private readonly Image _backdrop = new() { Stretch = Stretch.UniformToFill, Margin = new Thickness(-80) };
    private readonly Border _dim = new();
    private readonly TextBlock _date;
    private readonly TextBlock _time;
    private readonly FrameworkElement _card;
    private readonly Image _cover = new() { Stretch = Stretch.UniformToFill };
    private readonly TextBlock _title;
    private readonly TextBlock _artist;
    private readonly TextBlock _playGlyph;
    private readonly StackPanel _content;
    private readonly TranslateTransform _rise = new();
    private readonly DispatcherTimer _clock = new() { Interval = TimeSpan.FromSeconds(1) };
    private readonly DispatcherTimer _watch = new() { Interval = TimeSpan.FromMilliseconds(100) };

    private IntPtr _hwnd;
    private POINT _anchor;
    private long _shownTick;
    private DateTime _shownAt;
    private DateTime _cardTouched = DateTime.MinValue;
    private bool _closing;

    public event Action? Dismissed;
    public bool IsShowing => IsVisible && !_closing;

    public LockScreenWindow(MediaService media)
    {
        _media = media;
        WindowStyle = WindowStyle.None;
        AllowsTransparency = true;
        ResizeMode = ResizeMode.NoResize;
        ShowInTaskbar = false;
        ShowActivated = false;
        Topmost = true;
        Background = Brushes.Transparent;
        Left = 0;
        Top = 0;
        Width = SystemParameters.PrimaryScreenWidth;
        Height = SystemParameters.PrimaryScreenHeight;

        _backdrop.Effect = new BlurEffect { Radius = 26, KernelType = KernelType.Gaussian, RenderingBias = RenderingBias.Performance };
        RenderOptions.SetBitmapScalingMode(_backdrop, BitmapScalingMode.LowQuality);

        // --- Uhr ---
        _date = Glass.Text("", 26, FontWeights.Medium, 0.92);
        _date.HorizontalAlignment = HorizontalAlignment.Center;
        _time = new TextBlock
        {
            FontFamily = Glass.Font,
            FontSize = 168,
            FontWeight = FontWeights.SemiBold,
            Foreground = Glass.Solid(Glass.W(0.96)),
            HorizontalAlignment = HorizontalAlignment.Center,
            Margin = new Thickness(0, -18, 0, 0),
            Effect = new DropShadowEffect { BlurRadius = 30, ShadowDepth = 0, Opacity = 0.35, Color = Colors.Black },
        };
        TextOptions.SetTextFormattingMode(_time, TextFormattingMode.Ideal);

        // --- Musikkarte ---
        var coverBox = new Border
        {
            Width = 78,
            Height = 78,
            CornerRadius = new CornerRadius(16),
            Background = new LinearGradientBrush(Color.FromRgb(255, 95, 130), Color.FromRgb(175, 82, 222), 45),
            Child = new Grid { Children = { Glass.Glyph("", 30), _cover } },
            Clip = new RectangleGeometry(new Rect(0, 0, 78, 78), 16, 16),
        };
        _title = Glass.Text("", 18, FontWeights.SemiBold);
        _title.TextTrimming = TextTrimming.CharacterEllipsis;
        _artist = Glass.Text("", 14, null, 0.72);
        _artist.TextTrimming = TextTrimming.CharacterEllipsis;
        _artist.Margin = new Thickness(0, 2, 0, 0);
        var info = new StackPanel
        {
            VerticalAlignment = VerticalAlignment.Center,
            Margin = new Thickness(16, 0, 0, 0),
            Children = { _title, _artist },
        };
        var top = new DockPanel { LastChildFill = true };
        DockPanel.SetDock(coverBox, Dock.Left);
        top.Children.Add(coverBox);
        top.Children.Add(info);

        _playGlyph = Glass.Glyph("", 30);
        var controls = new Grid { Margin = new Thickness(0, 14, 0, 0) };
        for (int i = 0; i < 3; i++) controls.ColumnDefinitions.Add(new ColumnDefinition());
        var prev = MediaButton(Glass.Glyph("", 22), () => _media.Previous());
        var play = MediaButton(_playGlyph, () => _media.PlayPause());
        var next = MediaButton(Glass.Glyph("", 22), () => _media.Next());
        Grid.SetColumn(play, 1);
        Grid.SetColumn(next, 2);
        controls.Children.Add(prev);
        controls.Children.Add(play);
        controls.Children.Add(next);

        var cardInner = new StackPanel { Children = { top, controls } };
        var card = Glass.Surface(30, GlassTint.Dunkel, cardInner, 1.0, new Thickness(20, 20, 20, 12));
        card.Width = 440;
        card.Margin = new Thickness(0, 46, 0, 0);
        card.HorizontalAlignment = HorizontalAlignment.Center;
        card.Effect = new DropShadowEffect { BlurRadius = 40, ShadowDepth = 8, Opacity = 0.3, Direction = 270 };
        card.PreviewMouseDown += (_, _) => _cardTouched = DateTime.Now;
        _card = card;

        _content = new StackPanel
        {
            VerticalAlignment = VerticalAlignment.Center,
            HorizontalAlignment = HorizontalAlignment.Center,
            Margin = new Thickness(0, -40, 0, 0),
            RenderTransform = _rise,
            Children = { _date, _time, _card },
        };

        var hint = Glass.Text("Maus bewegen oder Taste drücken", 13, null, 0.55);
        hint.HorizontalAlignment = HorizontalAlignment.Center;
        hint.VerticalAlignment = VerticalAlignment.Bottom;
        hint.Margin = new Thickness(0, 0, 0, 34);

        var root = new Grid { ClipToBounds = true, Children = { _backdrop, _dim, _content, hint } };
        // Klick neben die Karte schliesst
        root.MouseLeftButtonDown += (_, e) =>
        {
            if (!_card.IsMouseOver) Dismiss();
        };
        Content = root;

        _clock.Tick += (_, _) => UpdateClock();
        _watch.Tick += (_, _) => WatchInput();
        _media.Changed += UpdateMedia;
        SourceInitialized += (_, _) =>
        {
            _hwnd = new WindowInteropHelper(this).Handle;
            long ex = GetWindowLongPtr(_hwnd, GWL_EXSTYLE).ToInt64();
            ex |= WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE;
            SetWindowLongPtr(_hwnd, GWL_EXSTYLE, (IntPtr)ex);
        };
        Closed += (_, _) =>
        {
            _clock.Stop();
            _watch.Stop();
            _media.Changed -= UpdateMedia;
        };
    }

    private FrameworkElement MediaButton(TextBlock glyph, Action click)
    {
        var b = new Border
        {
            Child = glyph,
            Padding = new Thickness(10, 6, 10, 6),
            Background = Brushes.Transparent,
            HorizontalAlignment = HorizontalAlignment.Center,
            Cursor = Cursors.Hand,
        };
        return Glass.Clickable(b, () =>
        {
            _cardTouched = DateTime.Now;
            click();
        });
    }

    /// Zeigt den Sperrbildschirm. Auf dem Desktop bleibt das (Live-)Hintergrundbild sichtbar,
    /// ueber Programmen wird ein einmalig aufgenommenes, unscharfes Standbild gezeigt.
    public void ShowNow()
    {
        if (IsShowing) return;
        _closing = false;
        bool desktop = SystemActions.IsDesktopLike(GetForegroundWindow());
        if (desktop)
        {
            _backdrop.Source = null;
            _dim.Background = new LinearGradientBrush(
                new GradientStopCollection
                {
                    new(Glass.K(0.18), 0),
                    new(Glass.K(0.30), 0.55),
                    new(Glass.K(0.50), 1),
                }, 90);
        }
        else
        {
            _backdrop.Source = Capture();
            _dim.Background = new LinearGradientBrush(
                new GradientStopCollection
                {
                    new(Glass.K(0.28), 0),
                    new(Glass.K(0.40), 0.55),
                    new(Glass.K(0.58), 1),
                }, 90);
        }

        UpdateClock();
        UpdateMedia();
        Opacity = 0;
        Show();
        _shownAt = DateTime.Now;
        GetCursorPos(out _anchor);
        _shownTick = Environment.TickCount64;
        _clock.Start();
        _watch.Start();

        BeginAnimation(OpacityProperty, new DoubleAnimation(1, TimeSpan.FromMilliseconds(700))
        {
            EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut },
        });
        _rise.Y = 24;
        _rise.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(0, TimeSpan.FromMilliseconds(900))
        {
            EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut },
        });
    }

    public void Dismiss()
    {
        if (!IsVisible || _closing) return;
        _closing = true;
        _watch.Stop();
        var fade = new DoubleAnimation(0, TimeSpan.FromMilliseconds(380))
        {
            EasingFunction = new CubicEase { EasingMode = EasingMode.EaseIn },
        };
        fade.Completed += (_, _) =>
        {
            if (!_closing) return;
            _clock.Stop();
            Hide();
            BeginAnimation(OpacityProperty, null);
            _backdrop.Source = null;
            _closing = false;
            Dismissed?.Invoke();
        };
        BeginAnimation(OpacityProperty, fade);
        _rise.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(-30, TimeSpan.FromMilliseconds(380)));
    }

    private static BitmapSource? Capture()
    {
        try
        {
            var b = System.Windows.Forms.Screen.PrimaryScreen!.Bounds;
            using var g = new ScreenGrabber();
            var wb = g.Grab(b.Left, b.Top, b.Width, b.Height, 4);
            if (wb == null) return null;
            var copy = new WriteableBitmap(wb);
            copy.Freeze();
            return copy;
        }
        catch (Exception ex)
        {
            Log.Error("Sperrbildschirm.Aufnahme", ex);
            return null;
        }
    }

    /// Jede echte Eingabe blendet aus: Maus deutlich bewegt, Taste, Mausrad oder Klick.
    private void WatchInput()
    {
        try
        {
            if ((DateTime.Now - _shownAt).TotalMilliseconds < 600) return; // kurze Schonfrist beim Einblenden
            if (InputTracker.LastActivity <= _shownTick + 600) return;
            bool cardClick = (DateTime.Now - _cardTouched).TotalMilliseconds < 700;
            switch (InputTracker.LastKind)
            {
                case InputTracker.Kind.Move:
                    GetCursorPos(out var cur);
                    double dx = cur.X - _anchor.X, dy = cur.Y - _anchor.Y;
                    if (dx * dx + dy * dy > 70 * 70 && !_card.IsMouseOver) Dismiss();
                    break;
                case InputTracker.Kind.Click:
                    break; // Klicks behandelt das Fenster selbst (neben die Karte = schliessen)
                default: // Taste, Mausrad
                    if (!cardClick && !_card.IsMouseOver) Dismiss();
                    break;
            }
        }
        catch (Exception ex)
        {
            Log.Error("Sperrbildschirm", ex);
        }
    }

    private void UpdateClock()
    {
        var now = DateTime.Now;
        var de = CultureInfo.GetCultureInfo("de-DE");
        _time.Text = now.ToString("HH:mm", de);
        _date.Text = now.ToString("dddd, d. MMMM", de);
    }

    private void UpdateMedia()
    {
        bool has = _media.HasSession && _media.Title.Length > 0;
        if (has)
        {
            _title.Text = _media.Title;
            _artist.Text = _media.Artist;
            _cover.Source = _media.Cover;
            _playGlyph.Text = _media.IsPlaying ? "" : "";
        }
        else if (DemoMedia)
        {
            _title.Text = "Midnight City";
            _artist.Text = "M83";
            _cover.Source = null;
            _playGlyph.Text = "";
            has = true;
        }
        _card.Visibility = has ? Visibility.Visible : Visibility.Collapsed;
    }
}
