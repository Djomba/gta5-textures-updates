using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using Forms = System.Windows.Forms;

namespace AdvocateHelperOverlay;

public partial class MainWindow : Window
{
    private readonly string _lawsPath;
    private readonly LawsRepository _repo;
    private List<LawItem> _laws = new();

    private Forms.NotifyIcon? _notifyIcon;
    private bool _reallyClose;

    public ObservableCollection<CalcRow> CalcRows { get; } = new();

    public MainWindow()
    {
        InitializeComponent();

        _lawsPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "laws.json");
        _repo = new LawsRepository(_lawsPath);
        _laws = _repo.LoadOrSeed(Seed);

        CalcDataGrid.ItemsSource = CalcRows;

        SeverityTag.Visibility = Visibility.Collapsed;
        OpacityPercentText.Text = $"{(int)(Opacity * 100)}%";

        InitTray();
    }

    private static List<LawItem> Seed() =>
    [
        new LawItem
        {
            Article = "17.1",
            Title = "Нарушение общественного порядка",
            Description = "Действия, нарушающие общественный порядок и спокойствие граждан...",
            Severity = "low",
            Bail = 2500
        },
        new LawItem
        {
            Article = "17.2",
            Title = "Нанесение легкого вреда здоровью",
            Description = "Нанесение легких телесных повреждений без применения оружия...",
            Severity = "dangerous",
            Bail = 4000
        },
        new LawItem
        {
            Article = "17.3",
            Title = "Угон транспортного средства",
            Description = "Незаконное завладение чужим транспортным средством без согласия собственника...",
            Severity = "dangerous",
            Bail = 5000
        },
        new LawItem
        {
            Article = "17.6",
            Title = "Незаконное хранение оружия",
            Description = "Хранение оружия, не имея соответствующей лицензии или разрешения...",
            Severity = "high",
            Bail = 15000
        }
    ];

    private void InitTray()
    {
        _notifyIcon = new Forms.NotifyIcon
        {
            Text = "Адвокат Хелпер",
            Icon = System.Drawing.SystemIcons.Application,
            Visible = true
        };

        var menu = new Forms.ContextMenuStrip();
        menu.Items.Add("Показать", null, (_, _) => ShowFromTray());
        menu.Items.Add(new Forms.ToolStripSeparator());
        menu.Items.Add("Выход", null, (_, _) => ExitApp());
        _notifyIcon.ContextMenuStrip = menu;

        _notifyIcon.DoubleClick += (_, _) => ShowFromTray();
    }

    private void ShowFromTray()
    {
        Show();
        WindowState = WindowState.Normal;
        Activate();
    }

    private void ExitApp()
    {
        _reallyClose = true;
        Close();
    }

    protected override void OnClosing(CancelEventArgs e)
    {
        base.OnClosing(e);

        if (_reallyClose)
        {
            if (_notifyIcon is not null)
            {
                _notifyIcon.Visible = false;
                _notifyIcon.Dispose();
                _notifyIcon = null;
            }

            return;
        }

        e.Cancel = true;
        Hide();
        _notifyIcon?.ShowBalloonTip(1500, "Адвокат Хелпер", "Приложение свернуто в трей. Двойной клик — открыть.", Forms.ToolTipIcon.Info);
    }

    private void RootGrid_OnMouseLeftButtonDown(object sender, MouseButtonEventArgs e)
    {
        if (e.ButtonState != MouseButtonState.Pressed)
        {
            return;
        }

        // Drag-anywhere, but don't interfere with normal UI interactions (text selection, grid clicks, buttons, slider).
        if (e.OriginalSource is DependencyObject d)
        {
            if (FindAncestor<System.Windows.Controls.Primitives.ButtonBase>(d) is not null ||
                FindAncestor<System.Windows.Controls.TextBox>(d) is not null ||
                FindAncestor<System.Windows.Controls.Primitives.TextBoxBase>(d) is not null ||
                FindAncestor<System.Windows.Controls.Primitives.Selector>(d) is not null ||
                FindAncestor<System.Windows.Controls.DataGrid>(d) is not null ||
                FindAncestor<System.Windows.Controls.Slider>(d) is not null)
            {
                return;
            }
        }

        try { DragMove(); }
        catch { /* ignore */ }
    }

    private static T? FindAncestor<T>(DependencyObject? current) where T : DependencyObject
    {
        while (current is not null)
        {
            if (current is T t)
            {
                return t;
            }

            current = VisualTreeHelper.GetParent(current);
        }

        return null;
    }

    private void OpacitySlider_OnValueChanged(object sender, RoutedPropertyChangedEventArgs<double> e)
    {
        Opacity = e.NewValue;
        OpacityPercentText.Text = $"{(int)(Opacity * 100)}%";
    }

    private void MinimizeButton_OnClick(object sender, RoutedEventArgs e)
    {
        WindowState = WindowState.Minimized;
    }

    private void CloseToTrayButton_OnClick(object sender, RoutedEventArgs e)
    {
        Close();
    }

    private void SearchButton_OnClick(object sender, RoutedEventArgs e)
    {
        var key = NormalizeArticle(SearchArticleTextBox.Text);
        if (string.IsNullOrWhiteSpace(key))
        {
            SetNotFound("Введите номер статьи (например, 17.3)");
            return;
        }

        var found = _laws.FirstOrDefault(x => NormalizeArticle(x.Article) == key);
        if (found is null)
        {
            SetNotFound($"Статья {key} не найдена");
            return;
        }

        ArticleTitleText.Text = $"Статья {found.Article} — {found.Title}";
        ArticleDescriptionText.Text = found.Description;
        ArticleBailText.Text = $"${found.Bail:N0}";

        var (label, brush) = SeverityToUi(found.Severity);
        SeverityTagText.Text = label;
        SeverityTag.Background = brush;
        SeverityTag.Visibility = Visibility.Visible;
    }

    private void SetNotFound(string message)
    {
        ArticleTitleText.Text = message;
        ArticleDescriptionText.Text = "";
        ArticleBailText.Text = "$0";
        SeverityTag.Visibility = Visibility.Collapsed;
    }

    private void CalculateButton_OnClick(object sender, RoutedEventArgs e)
    {
        CalcRows.Clear();
        CalcTotalText.Text = "Итого к оплате: $0";
        CalcDetailsText.Text = "";

        var raw = CalcArticlesTextBox.Text ?? "";
        var tokens = raw
            .Split([',', ';', '\n', '\r', '\t', ' '], StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
            .Select(NormalizeArticle)
            .Where(x => !string.IsNullOrWhiteSpace(x))
            .Distinct()
            .ToList();

        if (tokens.Count == 0)
        {
            CalcDetailsText.Text = "Введите статьи через пробел или запятую (например: 17.3 17.6).";
            return;
        }

        var found = new List<LawItem>();
        var missing = new List<string>();

        foreach (var t in tokens)
        {
            var item = _laws.FirstOrDefault(x => NormalizeArticle(x.Article) == t);
            if (item is null)
            {
                missing.Add(t);
                continue;
            }

            found.Add(item);
        }

        foreach (var it in found)
        {
            var (label, _) = SeverityToUi(it.Severity);
            CalcRows.Add(new CalcRow(it.Article, it.Title, label, $"${it.Bail:N0}", it.Bail));
        }

        var total = found.Sum(x => x.Bail);
        CalcTotalText.Text = $"Итого к оплате: ${total:N0}";

        var detailsParts = new List<string>();
        if (found.Count > 0)
        {
            var list = string.Join(" и ", found.Select(x => $"{x.Article} ({x.Title}, ${x.Bail:N0})"));
            detailsParts.Add($"Нарушены статьи {list}. Общая сумма залога: ${total:N0}." );
        }

        if (missing.Count > 0)
        {
            detailsParts.Add($"Не найдено в базе: {string.Join(", ", missing)}.");
        }

        CalcDetailsText.Text = string.Join(" ", detailsParts);
    }

    private static string NormalizeArticle(string? input)
    {
        return (input ?? string.Empty).Trim();
    }

    private static (string label, Brush brush) SeverityToUi(string? severity)
    {
        var s = LawsRepository.NormalizeSeverity(severity);
        return s switch
        {
            "low" => ("[Менее опасен]", new SolidColorBrush((Color)ColorConverter.ConvertFromString("#10B981"))),
            "dangerous" => ("[Опасен]", new SolidColorBrush((Color)ColorConverter.ConvertFromString("#F59E0B"))),
            "high" => ("[Более опасен]", new SolidColorBrush((Color)ColorConverter.ConvertFromString("#EF4444"))),
            _ => ("[Опасен]", new SolidColorBrush((Color)ColorConverter.ConvertFromString("#F59E0B")))
        };
    }

    private void OpenAdminButton_OnClick(object sender, RoutedEventArgs e)
    {
        var win = new Views.LawsEditorWindow(_lawsPath, _laws);
        win.Owner = this;
        win.WindowStartupLocation = WindowStartupLocation.CenterOwner;

        var ok = win.ShowDialog();
        if (ok == true)
        {
            _laws = _repo.LoadOrSeed(Seed);
            _notifyIcon?.ShowBalloonTip(1500, "Адвокат Хелпер", "Законы сохранены (laws.json обновлён).", Forms.ToolTipIcon.Info);
        }
    }

    private void ContactButton_OnClick(object sender, RoutedEventArgs e)
    {
        // TODO: замените на ваш email/ссылку
        var mailto = "mailto:developer@example.com?subject=Advocate%20Helper";
        try
        {
            Process.Start(new ProcessStartInfo(mailto) { UseShellExecute = true });
        }
        catch
        {
            // ignore
        }
    }

    public sealed record CalcRow(string Article, string Title, string SeverityLabel, string BailDisplay, int Bail);
}
