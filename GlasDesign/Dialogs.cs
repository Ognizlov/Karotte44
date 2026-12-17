using System.Drawing;
using System.Windows.Forms;

namespace GlasDesign;

/// Kleine dunkle Dialoge (Eingabe, Auswahl).
internal static class Dialogs
{
    private static readonly Color Bg = Color.FromArgb(32, 32, 36);
    private static readonly Color Fg = Color.FromArgb(240, 240, 245);
    private static readonly Color Accent = Color.FromArgb(96, 180, 255);

    private static Form NewForm(string title, int w, int h)
    {
        var f = new Form
        {
            Text = title,
            BackColor = Bg,
            ForeColor = Fg,
            Font = new Font("Segoe UI", 10f),
            FormBorderStyle = FormBorderStyle.FixedDialog,
            MaximizeBox = false,
            MinimizeBox = false,
            StartPosition = FormStartPosition.CenterScreen,
            ClientSize = new Size(w, h),
            TopMost = true,
            ShowInTaskbar = true,
            AutoScaleMode = AutoScaleMode.Dpi,
            AutoScaleDimensions = new SizeF(96, 96),
        };
        try { f.Icon = TrayIcons.AppIcon; } catch { }
        f.HandleCreated += (_, _) => Native.SetDwmInt(f.Handle, Native.DWMWA_USE_IMMERSIVE_DARK_MODE, 1);
        return f;
    }

    private static Button NewButton(string text, DialogResult result, bool primary)
    {
        var b = new Button
        {
            Text = text,
            DialogResult = result,
            FlatStyle = FlatStyle.Flat,
            BackColor = primary ? Accent : Color.FromArgb(56, 56, 62),
            ForeColor = primary ? Color.Black : Fg,
            Size = new Size(110, 32),
        };
        b.FlatAppearance.BorderSize = 0;
        return b;
    }

    public static string? Input(string title, string label, string value, bool password = false)
    {
        using var f = NewForm(title, 360, 130);
        var l = new Label { Text = label, AutoSize = true, Location = new Point(16, 14) };
        var t = new TextBox
        {
            Text = value,
            Location = new Point(16, 40),
            Width = 328,
            BackColor = Color.FromArgb(48, 48, 54),
            ForeColor = Fg,
            BorderStyle = BorderStyle.FixedSingle,
            UseSystemPasswordChar = password,
        };
        var ok = NewButton("OK", DialogResult.OK, true);
        ok.Location = new Point(234, 84);
        var cancel = NewButton("Abbrechen", DialogResult.Cancel, false);
        cancel.Location = new Point(116, 84);
        f.Controls.AddRange(new Control[] { l, t, ok, cancel });
        f.AcceptButton = ok;
        f.CancelButton = cancel;
        f.Shown += (_, _) => { f.Activate(); t.SelectAll(); t.Focus(); };
        return f.ShowDialog() == DialogResult.OK ? t.Text : null;
    }

    public static List<string> Pick(string title, List<string> items, Func<string, string> label)
    {
        using var f = NewForm(title, 380, 460);
        var l = new Label { Text = "Was soll ins Widget?", AutoSize = true, Location = new Point(16, 12) };
        var list = new CheckedListBox
        {
            Location = new Point(16, 40),
            Size = new Size(348, 340),
            BackColor = Color.FromArgb(44, 44, 50),
            ForeColor = Fg,
            BorderStyle = BorderStyle.None,
            CheckOnClick = true,
            IntegralHeight = false,
        };
        foreach (var i in items) list.Items.Add(label(i));
        var all = new CheckBox { Text = "Alle auswählen", AutoSize = true, Location = new Point(16, 390) };
        all.CheckedChanged += (_, _) =>
        {
            for (int i = 0; i < list.Items.Count; i++) list.SetItemChecked(i, all.Checked);
        };
        var ok = NewButton("Hinzufügen", DialogResult.OK, true);
        ok.Location = new Point(254, 416);
        var cancel = NewButton("Abbrechen", DialogResult.Cancel, false);
        cancel.Location = new Point(136, 416);
        f.Controls.AddRange(new Control[] { l, list, all, ok, cancel });
        f.AcceptButton = ok;
        f.CancelButton = cancel;
        f.Shown += (_, _) => f.Activate();
        if (f.ShowDialog() != DialogResult.OK) return new List<string>();
        return list.CheckedIndices.Cast<int>().Select(i => items[i]).ToList();
    }
}
