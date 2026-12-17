using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Shapes;

namespace GlasDesign;

/// Leuchtende Kugel (Erkennungszeichen des Assistenten). Dreht sich, solange er denkt oder zuhoert.
internal sealed class AssistantOrb : Grid
{
    private readonly RotateTransform _spin = new();
    private readonly ScaleTransform _pulse = new(1, 1);
    private bool _active;

    public AssistantOrb(double size)
    {
        Width = size;
        Height = size;
        RenderTransformOrigin = new Point(0.5, 0.5);
        RenderTransform = _pulse;
        var baseFill = new RadialGradientBrush
        {
            GradientOrigin = new Point(0.32, 0.28),
            Center = new Point(0.45, 0.42),
            RadiusX = 0.75,
            RadiusY = 0.75,
            GradientStops =
            {
                new GradientStop(Color.FromRgb(255, 235, 250), 0.0),
                new GradientStop(Color.FromRgb(255, 92, 180), 0.32),
                new GradientStop(Color.FromRgb(146, 92, 255), 0.66),
                new GradientStop(Color.FromRgb(56, 150, 255), 1.0),
            },
        };
        Children.Add(new Ellipse { Fill = baseFill });
        var swirl = new Ellipse
        {
            Fill = new LinearGradientBrush(
                new GradientStopCollection
                {
                    new(Color.FromArgb(0, 80, 230, 255), 0.0),
                    new(Color.FromArgb(170, 80, 230, 255), 0.5),
                    new(Color.FromArgb(0, 255, 120, 200), 1.0),
                }, new Point(0, 0), new Point(1, 1)),
            RenderTransformOrigin = new Point(0.5, 0.5),
            RenderTransform = _spin,
            Opacity = 0.7,
        };
        Children.Add(swirl);
        Children.Add(new Ellipse
        {
            Width = size * 0.5,
            Height = size * 0.3,
            VerticalAlignment = VerticalAlignment.Top,
            HorizontalAlignment = HorizontalAlignment.Center,
            Margin = new Thickness(0, size * 0.08, size * 0.12, 0),
            Fill = new LinearGradientBrush(Color.FromArgb(150, 255, 255, 255), Color.FromArgb(0, 255, 255, 255), 90),
        });
        Children.Add(new Ellipse { Stroke = new SolidColorBrush(Color.FromArgb(120, 255, 255, 255)), StrokeThickness = 1 });
        Effect = new System.Windows.Media.Effects.DropShadowEffect
        {
            Color = Color.FromRgb(190, 90, 255),
            BlurRadius = size * 0.45,
            ShadowDepth = 0,
            Opacity = 0.55,
        };
    }

    /// Animation an/aus (aus = keine Rechenleistung).
    public bool Active
    {
        get => _active;
        set
        {
            if (value == _active) return;
            _active = value;
            if (value)
            {
                _spin.BeginAnimation(RotateTransform.AngleProperty,
                    new DoubleAnimation(0, 360, TimeSpan.FromSeconds(1.6)) { RepeatBehavior = RepeatBehavior.Forever });
                var p = new DoubleAnimation(1, 1.08, TimeSpan.FromMilliseconds(600))
                {
                    AutoReverse = true,
                    RepeatBehavior = RepeatBehavior.Forever,
                    EasingFunction = new SineEase { EasingMode = EasingMode.EaseInOut },
                };
                _pulse.BeginAnimation(ScaleTransform.ScaleXProperty, p);
                _pulse.BeginAnimation(ScaleTransform.ScaleYProperty, p);
            }
            else
            {
                _spin.BeginAnimation(RotateTransform.AngleProperty, null);
                _pulse.BeginAnimation(ScaleTransform.ScaleXProperty, null);
                _pulse.BeginAnimation(ScaleTransform.ScaleYProperty, null);
            }
        }
    }
}

/// Chat-Fenster des KI-Assistenten (Gemini oder Claude) im Glas-Stil: Text eintippen oder per Mikrofon fragen,
/// Antworten werden angezeigt und auf Wunsch vorgelesen.
internal sealed class AssistantWindow : GlassWindow
{
    private const double PanelW = 440, PanelH = 620, Pad = 18;

    private readonly AssistantBrain _brain;
    private readonly AssistantVoice _voice = new();
    private readonly StackPanel _messages = new();
    private readonly ScrollViewer _scroll;
    private readonly TextBox _input;
    private readonly TextBlock _placeholder;
    private readonly AssistantOrb _orb = new(34);
    private readonly TextBlock _subtitle;
    private readonly Border _micBtn;
    private readonly TextBlock _micGlyph;
    private readonly Border _sendBtn;
    private readonly TextBlock _speakGlyph;
    private readonly Border _keyCard;
    private readonly TextBlock _title;
    private TextBlock? _keyText;
    private readonly ScaleTransform _openScale = new(1, 1);
    private FrameworkElement? _typing;
    private CancellationTokenSource? _listenCts, _askCts;
    private bool _busy, _listening, _dialogOpen, _lastWasVoice, _fromWidget;

    public DateTime LastHidden { get; private set; } = DateTime.MinValue;

    public AssistantWindow(Settings s, AssistantBrain brain) : base(s, snapshotOnly: true)
    {
        _brain = brain;
        NoActivate = false;
        MinDim = 0.26;
        Title = "GlasDesign KI-Assistent";
        Radius = 30;
        SetSurfaceSize(PanelW, PanelH);

        // --- Kopfzeile ---
        var title = _title = Glass.Text(AssistantHub.Name, 17, FontWeights.SemiBold);
        _subtitle = Glass.Text("KI-Assistent · frag mich etwas", 11.5, FontWeights.Medium, 0.65);
        var titles = new StackPanel { Margin = new Thickness(10, 0, 0, 0), VerticalAlignment = VerticalAlignment.Center, Children = { title, _subtitle } };
        var left = new StackPanel { Orientation = Orientation.Horizontal, Children = { _orb, titles } };
        _speakGlyph = Glass.Glyph(S.AssistantSpeak ? "\uE767" : "\uE74F", 14);
        var buttons = new StackPanel
        {
            Orientation = Orientation.Horizontal,
            HorizontalAlignment = HorizontalAlignment.Right,
            VerticalAlignment = VerticalAlignment.Center,
            Children =
            {
                HeaderButton(_speakGlyph, "Antworten vorlesen an/aus", ToggleSpeak),
                HeaderButton(Glass.Glyph("\uE710", 14), "Neuer Chat", NewChat),
                HeaderButton(Glass.Glyph("\uE711", 13), "Schließen", Close2),
            },
        };
        var header = new Grid { Height = 44, Children = { left, buttons }, Margin = new Thickness(0, 0, 0, 10) };

        // --- Schluessel fehlt ---
        _keyCard = BuildKeyCard();

        // --- Nachrichten ---
        _messages.Margin = new Thickness(0, 4, 0, 8);
        _scroll = new ScrollViewer
        {
            VerticalScrollBarVisibility = ScrollBarVisibility.Hidden,
            HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled,
            Content = _messages,
            PanningMode = PanningMode.VerticalOnly,
        };

        // --- Eingabe ---
        _input = new TextBox
        {
            Background = Brushes.Transparent,
            BorderThickness = new Thickness(0),
            Foreground = Brushes.White,
            CaretBrush = Brushes.White,
            FontFamily = Glass.Font,
            FontSize = 14.5,
            TextWrapping = TextWrapping.Wrap,
            AcceptsReturn = false,
            MaxHeight = 90,
            VerticalContentAlignment = VerticalAlignment.Center,
            Margin = new Thickness(16, 8, 96, 8),
        };
        _placeholder = Glass.Text("Frag mich etwas …", 14.5, null, 0.5);
        _placeholder.IsHitTestVisible = false;
        _placeholder.VerticalAlignment = VerticalAlignment.Center;
        _placeholder.Margin = new Thickness(18, 0, 96, 0);
        _input.TextChanged += (_, _) => UpdateInputState();
        _input.PreviewKeyDown += (_, e) =>
        {
            if (e.Key == Key.Enter && Keyboard.Modifiers == ModifierKeys.None)
            {
                e.Handled = true;
                _ = SendAsync(_input.Text, false);
            }
        };
        _micGlyph = Glass.Glyph("\uE720", 17);
        _micBtn = RoundButton(_micGlyph, "Sprechen (Mikrofon)", () => _ = ToggleListenAsync(), true);
        _micBtn.Margin = new Thickness(0, 0, 6, 0);
        _sendBtn = RoundButton(Glass.Glyph("\uE724", 15), "Senden (Enter)", () => _ = SendAsync(_input.Text, false), false);
        _sendBtn.Margin = new Thickness(0, 0, 50, 0);
        _sendBtn.Visibility = Visibility.Collapsed;
        var btnRow = new Grid
        {
            HorizontalAlignment = HorizontalAlignment.Right,
            VerticalAlignment = VerticalAlignment.Center,
            Children = { _sendBtn, _micBtn },
        };
        _micBtn.HorizontalAlignment = HorizontalAlignment.Right;
        _sendBtn.HorizontalAlignment = HorizontalAlignment.Right;
        var inputInner = new Grid { MinHeight = 52, Children = { _placeholder, _input, btnRow } };
        var inputBox = Glass.Surface(26, S.Glass, inputInner, 1.4);
        inputBox.Margin = new Thickness(0, 8, 0, 0);

        var root = new DockPanel { Margin = new Thickness(Pad, Pad - 4, Pad, Pad), LastChildFill = true };
        DockPanel.SetDock(header, Dock.Top);
        DockPanel.SetDock(_keyCard, Dock.Top);
        DockPanel.SetDock(inputBox, Dock.Bottom);
        root.Children.Add(header);
        root.Children.Add(_keyCard);
        root.Children.Add(inputBox);
        root.Children.Add(_scroll);
        GlassContent = root;

        AnimationRoot.RenderTransform = _openScale;
        AnimationRoot.RenderTransformOrigin = new Point(0.5, 1);

        ShowWelcome();
        UpdateKeyCard();

        Deactivated += (_, _) =>
        {
            // waehrend einer Anfrage, beim Zuhoeren oder bei offenen Dialogen offen bleiben
            if (_busy || _listening || _dialogOpen || Program.DemoMode) return;
            Close2();
        };
        KeyDown += (_, e) => { if (e.Key == Key.Escape) Close2(); };
        IsVisibleChanged += (_, _) =>
        {
            if (IsVisible)
            {
                _orb.Active = _busy || _listening || _voice.IsSpeaking;
                if (_busy && _typing == null) ShowTyping(true);
                return;
            }
            LastHidden = DateTime.Now;
            if (!_fromWidget) _listenCts?.Cancel();
            // Unsichtbare Animationen anhalten (sonst rechnet WPF weiter)
            _orb.Active = false;
            if (_typing != null) ShowTyping(false);
        };
        _voice.Recognizing += () => Dispatcher.BeginInvoke(() =>
        {
            SetStatus("versteht …");
            AssistantHub.Set(AssistantHub.Mode.Thinking, "…");
            if (S.AssistantSounds) _ = Chime.PlayDoneAsync();
        });
        _voice.SpeakingEnded += () => Dispatcher.BeginInvoke(OnSpeakingEnded);
        GeminiBrain.Progress += msg => Dispatcher.BeginInvoke(() => { if (_busy) SetStatus(msg); });
        Closed += (_, _) =>
        {
            _listenCts?.Cancel();
            _askCts?.Cancel();
            _voice.Dispose();
        };
    }

    // ------------------------------------------------------------------
    // Aufbau
    // ------------------------------------------------------------------

    private static FrameworkElement HeaderButton(TextBlock glyph, string tip, Action a)
    {
        glyph.HorizontalAlignment = HorizontalAlignment.Center;
        glyph.VerticalAlignment = VerticalAlignment.Center;
        var b = new Border
        {
            Width = 32,
            Height = 32,
            CornerRadius = new CornerRadius(16),
            Background = Glass.Solid(Glass.W(0.10)),
            Child = glyph,
            Margin = new Thickness(6, 0, 0, 0),
            ToolTip = tip,
        };
        b.MouseEnter += (_, _) => b.Background = Glass.Solid(Glass.W(0.2));
        b.MouseLeave += (_, _) => b.Background = Glass.Solid(Glass.W(0.10));
        return Glass.Clickable(b, a);
    }

    private static Border RoundButton(TextBlock glyph, string tip, Action a, bool gradient)
    {
        glyph.HorizontalAlignment = HorizontalAlignment.Center;
        glyph.VerticalAlignment = VerticalAlignment.Center;
        var b = new Border
        {
            Width = 40,
            Height = 40,
            CornerRadius = new CornerRadius(20),
            Background = gradient
                ? new LinearGradientBrush(Color.FromRgb(255, 92, 180), Color.FromRgb(90, 140, 255), 45)
                : Glass.Solid(Color.FromRgb(10, 132, 255)),
            Child = glyph,
            ToolTip = tip,
            RenderTransformOrigin = new Point(0.5, 0.5),
            RenderTransform = new ScaleTransform(1, 1),
        };
        var st = (ScaleTransform)b.RenderTransform;
        b.MouseEnter += (_, _) => { Glass.Animate(st, ScaleTransform.ScaleXProperty, 1.08); Glass.Animate(st, ScaleTransform.ScaleYProperty, 1.08); };
        b.MouseLeave += (_, _) => { Glass.Animate(st, ScaleTransform.ScaleXProperty, 1); Glass.Animate(st, ScaleTransform.ScaleYProperty, 1); };
        Glass.Clickable(b, a);
        return b;
    }

    private Border BuildKeyCard()
    {
        var text = _keyText = Glass.Text(KeyCardText(), 12.5, FontWeights.Medium, 0.9);
        text.TextWrapping = TextWrapping.Wrap;
        FrameworkElement Btn(string label, bool primary, Action a)
        {
            var t = Glass.Text(label, 12.5, FontWeights.SemiBold);
            t.Foreground = primary ? Brushes.Black : Brushes.White;
            var b = new Border
            {
                Padding = new Thickness(12, 6, 12, 6),
                CornerRadius = new CornerRadius(14),
                Background = primary ? Glass.Solid(Color.FromRgb(255, 255, 255)) : Glass.Solid(Glass.W(0.14)),
                Child = t,
                Margin = new Thickness(0, 8, 8, 0),
            };
            return Glass.Clickable(b, a);
        }
        var row = new StackPanel
        {
            Orientation = Orientation.Horizontal,
            Children =
            {
                Btn("Schlüssel eintragen", true, AskForKey),
                Btn("Schlüssel holen", false, () => SystemActions.Launch(AiProvider.KeyUrl)),
            },
        };
        var sp = new StackPanel { Children = { text, row } };
        return new Border
        {
            CornerRadius = new CornerRadius(18),
            Background = new LinearGradientBrush(Color.FromArgb(120, 255, 92, 180), Color.FromArgb(110, 90, 140, 255), 20),
            Padding = new Thickness(14, 12, 14, 12),
            Margin = new Thickness(0, 0, 0, 10),
            Child = sp,
        };
    }

    private static string KeyCardText() => AiProvider.IsGemini
        ? "Damit ich antworten kann, brauche ich einen Gemini-Schlüssel von Google. Den gibt es kostenlos: " +
          "„Schlüssel holen“ → mit Google-Konto anmelden → „Create API key“ → kopieren und hier eintragen."
        : "Damit ich antworten kann, brauche ich einen API-Schlüssel von Anthropic " +
          "(kostenpflichtig, wird pro Anfrage abgerechnet).";

    private void UpdateKeyCard()
    {
        _title.Text = AssistantHub.Name;
        if (_keyText != null) _keyText.Text = KeyCardText();
        _keyCard.Visibility = AssistantKey.Available ? Visibility.Collapsed : Visibility.Visible;
    }

    private void AskForKey()
    {
        _dialogOpen = true;
        try
        {
            var key = Dialogs.Input("KI-Assistent", AiProvider.KeyPrompt, "", password: true);
            if (!string.IsNullOrWhiteSpace(key))
            {
                AssistantKey.Save(key);
                UpdateKeyCard();
                AddInfo("Schlüssel gespeichert (verschlüsselt). Los geht's!");
            }
        }
        catch (Exception ex)
        {
            Log.Error("KI-Schlüssel", ex);
        }
        finally
        {
            _dialogOpen = false;
            Activate();
        }
    }

    private void ShowWelcome()
    {
        _messages.Children.Clear();
        var orb = new AssistantOrb(64) { Margin = new Thickness(0, 26, 0, 14), HorizontalAlignment = HorizontalAlignment.Center };
        var hello = Glass.Text("Hey! Wie kann ich helfen?", 19, FontWeights.SemiBold);
        hello.HorizontalAlignment = HorizontalAlignment.Center;
        var sub = Glass.Text("Tippe eine Frage oder drück aufs Mikrofon und sprich.", 12.5, FontWeights.Medium, 0.65);
        sub.HorizontalAlignment = HorizontalAlignment.Center;
        sub.Margin = new Thickness(0, 4, 0, 18);
        var chips = new WrapPanel { HorizontalAlignment = HorizontalAlignment.Center };
        foreach (var q in new[] { "Wie wird das Wetter morgen?", "Öffne Spotify", "Nächstes Lied", "Mach leiser", "Wie ausgelastet ist mein PC?", "Erzähl mir einen Witz" })
        {
            var t = Glass.Text(q, 12.5, FontWeights.Medium, 0.95);
            var chip = new Border
            {
                Padding = new Thickness(12, 7, 12, 7),
                Margin = new Thickness(4),
                CornerRadius = new CornerRadius(16),
                Background = Glass.Solid(Glass.W(0.12)),
                BorderBrush = Glass.Solid(Glass.W(0.18)),
                BorderThickness = new Thickness(1),
                Child = t,
            };
            chip.MouseEnter += (_, _) => chip.Background = Glass.Solid(Glass.W(0.22));
            chip.MouseLeave += (_, _) => chip.Background = Glass.Solid(Glass.W(0.12));
            Glass.Clickable(chip, () => _ = SendAsync(q, false));
            chips.Children.Add(chip);
        }
        _messages.Children.Add(new StackPanel { Children = { orb, hello, sub, chips } });
    }

    // ------------------------------------------------------------------
    // Nachrichten
    // ------------------------------------------------------------------

    private void ClearWelcome()
    {
        if (_messages.Children.Count == 1 && _messages.Children[0] is StackPanel sp && sp.Children.Count > 0 && sp.Children[0] is AssistantOrb)
            _messages.Children.Clear();
    }

    private void AddBubble(string text, bool user, bool error = false)
    {
        ClearWelcome();
        var t = Glass.Text(text, 14, FontWeights.Normal);
        t.TextWrapping = TextWrapping.Wrap;
        t.LineHeight = 20;
        var bubble = new Border
        {
            Child = t,
            Padding = new Thickness(14, 9, 14, 10),
            MaxWidth = PanelW * 0.78,
            Margin = new Thickness(user ? 40 : 0, 4, user ? 0 : 40, 4),
            HorizontalAlignment = user ? HorizontalAlignment.Right : HorizontalAlignment.Left,
            CornerRadius = user ? new CornerRadius(20, 20, 6, 20) : new CornerRadius(20, 20, 20, 6),
            Background = error
                ? Glass.Solid(Color.FromArgb(150, 200, 60, 70))
                : user
                    ? new LinearGradientBrush(Color.FromArgb(235, 30, 140, 255), Color.FromArgb(235, 90, 110, 255), 90)
                    : Glass.Solid(Glass.K(0.34)),
            BorderBrush = Glass.Solid(Glass.W(user ? 0.0 : 0.12)),
            BorderThickness = new Thickness(1),
            ContextMenu = Glass.Menu(("Kopieren", () => { try { Clipboard.SetText(text); } catch { } })),
        };
        AppendAnimated(bubble);
    }

    private void AddAction(string text)
    {
        ClearWelcome();
        var icon = Glass.Glyph("\uE73E", 11, 0.7);
        var t = Glass.Text(text, 11.5, FontWeights.Medium, 0.7);
        t.Margin = new Thickness(6, 0, 0, 0);
        t.TextTrimming = TextTrimming.CharacterEllipsis;
        var row = new StackPanel { Orientation = Orientation.Horizontal, Margin = new Thickness(8, 2, 0, 2), Children = { icon, t } };
        AppendAnimated(row);
    }

    private void AddInfo(string text)
    {
        ClearWelcome();
        var t = Glass.Text(text, 12, FontWeights.Medium, 0.7);
        t.TextWrapping = TextWrapping.Wrap;
        t.HorizontalAlignment = HorizontalAlignment.Center;
        t.TextAlignment = TextAlignment.Center;
        t.Margin = new Thickness(10, 6, 10, 6);
        AppendAnimated(t);
    }

    private void AppendAnimated(FrameworkElement el)
    {
        var tt = new TranslateTransform(0, 12);
        el.RenderTransform = tt;
        el.Opacity = 0;
        _messages.Children.Add(el);
        el.BeginAnimation(OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(220)));
        tt.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(12, 0, TimeSpan.FromMilliseconds(260))
        {
            EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut },
        });
        Dispatcher.BeginInvoke(() => _scroll.ScrollToEnd(), System.Windows.Threading.DispatcherPriority.Loaded);
    }

    private void ShowTyping(bool on)
    {
        if (_typing != null)
        {
            _messages.Children.Remove(_typing);
            _typing = null;
        }
        if (!on) return;
        var dots = new StackPanel { Orientation = Orientation.Horizontal };
        for (int i = 0; i < 3; i++)
        {
            var e = new Ellipse { Width = 7, Height = 7, Fill = Brushes.White, Margin = new Thickness(3, 0, 3, 0), Opacity = 0.3 };
            e.BeginAnimation(OpacityProperty, new DoubleAnimation(0.25, 1, TimeSpan.FromMilliseconds(420))
            {
                AutoReverse = true,
                RepeatBehavior = RepeatBehavior.Forever,
                BeginTime = TimeSpan.FromMilliseconds(i * 140),
            });
            dots.Children.Add(e);
        }
        _typing = new Border
        {
            Child = dots,
            Padding = new Thickness(14, 12, 14, 12),
            Margin = new Thickness(0, 4, 0, 4),
            HorizontalAlignment = HorizontalAlignment.Left,
            CornerRadius = new CornerRadius(20, 20, 20, 6),
            Background = Glass.Solid(Glass.K(0.34)),
        };
        _messages.Children.Add(_typing);
        Dispatcher.BeginInvoke(() => _scroll.ScrollToEnd(), System.Windows.Threading.DispatcherPriority.Loaded);
    }

    private void UpdateInputState()
    {
        bool hasText = _input.Text.Length > 0;
        _placeholder.Visibility = hasText ? Visibility.Collapsed : Visibility.Visible;
        _sendBtn.Visibility = hasText ? Visibility.Visible : Visibility.Collapsed;
    }

    private void SetStatus(string text) => _subtitle.Text = text;

    // ------------------------------------------------------------------
    // Fragen, Zuhoeren, Vorlesen
    // ------------------------------------------------------------------

    private async Task SendAsync(string text, bool spoken)
    {
        text = text.Trim();
        if (text.Length == 0 || _busy) return;
        _voice.StopSpeaking();
        _lastWasVoice = spoken;
        _input.Text = "";
        AddBubble(text, true);
        _busy = true;
        _orb.Active = IsVisible;
        SetStatus("denkt nach …");
        AssistantHub.Set(AssistantHub.Mode.Thinking, text);
        ShowTyping(true);
        _askCts = new CancellationTokenSource();
        AssistantReply reply;
        try
        {
            var ct = _askCts.Token;
            reply = await Task.Run(() => _brain.AskAsync(text, ct), ct);
        }
        catch (OperationCanceledException)
        {
            reply = new AssistantReply("Abgebrochen.", Array.Empty<string>(), true);
        }
        catch (Exception ex)
        {
            Log.Error("KI-Assistent", ex);
            reply = new AssistantReply("Das hat nicht geklappt: " + ex.Message, Array.Empty<string>(), true);
        }
        finally
        {
            _busy = false;
            _askCts = null;
        }
        ShowTyping(false);
        foreach (var a in reply.Actions) AddAction(a);
        var answer = reply.Text.Length > 0 ? reply.Text : "Erledigt.";
        AddBubble(answer, false, reply.IsError);
        UpdateKeyCard();
        bool speak = S.AssistantSpeak && !reply.IsError;
        if (speak)
        {
            SetStatus("spricht …");
            AssistantHub.Set(AssistantHub.Mode.Speaking, answer);
            await _voice.SpeakAsync(answer);
        }
        else
        {
            _orb.Active = false;
            SetStatus("KI-Assistent · frag mich etwas");
            AssistantHub.Set(AssistantHub.Mode.Idle, answer);
            _fromWidget = false;
        }
    }

    private void OnSpeakingEnded()
    {
        if (_busy || _listening) return;
        _orb.Active = false;
        SetStatus("KI-Assistent · frag mich etwas");
        AssistantHub.Set(AssistantHub.Mode.Idle);
        // Hat der Assistent per Sprache eine Rueckfrage gestellt? Dann gleich wieder zuhoeren.
        if (_lastWasVoice && (IsVisible || _fromWidget) && _messages.Children.Count > 0 &&
            _messages.Children[^1] is Border { Child: TextBlock tb } && tb.Text.TrimEnd().EndsWith('?'))
            _ = ToggleListenAsync();
        else _fromWidget = false;
    }

    /// Vom Desktop-Widget aus: zuhoeren, ohne das Chat-Fenster zu oeffnen.
    public void ListenFromWidget()
    {
        if (_listening) { _listenCts?.Cancel(); return; }
        if (_busy) return;
        if (_voice.IsSpeaking) { _voice.StopSpeaking(); OnSpeakingEnded(); return; }
        if (!AssistantKey.Available)
        {
            AssistantHub.Set(AssistantHub.Mode.Idle, "Ich brauche erst einen Schlüssel – öffne den Chat mit Doppelklick.");
            return;
        }
        _fromWidget = true;
        _ = ToggleListenAsync();
    }

    private async Task ToggleListenAsync()
    {
        if (_listening)
        {
            _listenCts?.Cancel();
            return;
        }
        if (_busy) return;
        _voice.StopSpeaking();
        if (AiProvider.IsGemini) NetHttp.Warmup(); // Verbindung schon aufbauen, waehrend du sprichst
        _listening = true;
        _listenCts = new CancellationTokenSource();
        _orb.Active = IsVisible;
        SetStatus("hört zu …");
        AssistantHub.Set(AssistantHub.Mode.Listening, "Ich höre zu …");
        _placeholder.Text = "Ich höre zu …";
        _micGlyph.Text = "\uE71A"; // Stopp
        var pulse = new DoubleAnimation(1, 0.55, TimeSpan.FromMilliseconds(520)) { AutoReverse = true, RepeatBehavior = RepeatBehavior.Forever };
        _micBtn.BeginAnimation(OpacityProperty, pulse);
        (string? text, string? error) res;
        try
        {
            if (S.AssistantSounds) await Chime.PlayStartAsync(); // eigener Ton, bevor das Mikrofon aufnimmt
            res = await _voice.ListenAsync(_listenCts.Token);
        }
        finally
        {
            _listening = false;
            _listenCts = null;
            _micBtn.BeginAnimation(OpacityProperty, null);
            _micBtn.Opacity = 1;
            _micGlyph.Text = "\uE720";
            _placeholder.Text = "Frag mich etwas …";
            _orb.Active = false;
            SetStatus("KI-Assistent · frag mich etwas");
        }
        if (res.error != null) AddBubble(res.error, false, true);
        if (!string.IsNullOrWhiteSpace(res.text)) await SendAsync(res.text!, true);
        else
        {
            AssistantHub.Set(AssistantHub.Mode.Idle, res.error ?? "");
            _fromWidget = false;
        }
    }

    private void ToggleSpeak()
    {
        S.AssistantSpeak = !S.AssistantSpeak;
        S.Save();
        _speakGlyph.Text = S.AssistantSpeak ? "\uE767" : "\uE74F";
        if (!S.AssistantSpeak) _voice.StopSpeaking();
    }

    private void NewChat()
    {
        _askCts?.Cancel();
        _voice.StopSpeaking();
        _brain.Reset();
        ShowWelcome();
    }

    // ------------------------------------------------------------------
    // Oeffnen / Schliessen
    // ------------------------------------------------------------------

    public void ShowAt(double left, double top, bool listen = false)
    {
        SetSurfacePosition(left, top);
        if (AiProvider.IsGemini && AssistantKey.Available) NetHttp.Warmup();
        Show();
        Activate();
        Native.SetForegroundWindow(Hwnd);
        _input.Focus();
        Keyboard.Focus(_input);
        UpdateKeyCard();
        _openScale.ScaleX = _openScale.ScaleY = 0.92;
        Glass.Animate(_openScale, ScaleTransform.ScaleXProperty, 1, 240);
        Glass.Animate(_openScale, ScaleTransform.ScaleYProperty, 1, 240);
        BeginAnimation(OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(160)));
        if (listen && AssistantKey.Available) _ = ToggleListenAsync();
    }

    public void Close2()
    {
        _voice.StopSpeaking();
        if (IsVisible) Hide();
    }

    /// Nur fuer den Testlauf: Beispiel-Unterhaltung ohne echte Anfrage zeigen.
    public void DemoConversation()
    {
        _keyCard.Visibility = Visibility.Collapsed;
        AddBubble("Wie wird das Wetter morgen in Berlin?", true);
        AddAction("Websuche: Wetter Berlin morgen");
        AddBubble("Morgen wird es in Berlin bewölkt mit etwa 4 Grad, am Nachmittag kann es leicht regnen. Nimm lieber einen Schirm mit.", false);
        AddBubble("Öffne Spotify und spiel was Entspanntes", true);
        AddAction("App öffnen: Spotify");
        AddAction("Musik: Play/Pause");
        AddBubble("Spotify ist offen und die Musik läuft. Viel Spaß!", false);
        _orb.Active = true;
        SetStatus("hört zu …");
    }
}
