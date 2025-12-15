using System.Collections.ObjectModel;
using System.IO;
using System.Linq;
using System.Windows;

namespace AdvocateHelperOverlay.Views;

public partial class LawsEditorWindow : Window
{
    private readonly string _jsonPath;
    private readonly LawsRepository _repo;

    public ObservableCollection<LawItemEditorRow> Rows { get; } = new();

    public LawsEditorWindow(string jsonPath, List<LawItem> current)
    {
        InitializeComponent();

        _jsonPath = jsonPath;
        _repo = new LawsRepository(_jsonPath);

        foreach (var it in current.OrderBy(x => x.Article))
        {
            Rows.Add(LawItemEditorRow.From(it));
        }

        EditorGrid.ItemsSource = Rows;
        DataContext = this;
    }

    private void SaveButton_OnClick(object sender, RoutedEventArgs e)
    {
        var cleaned = Rows
            .Select(r => r.ToModel())
            .Where(m => !string.IsNullOrWhiteSpace(m.Article))
            .ToList();

        try
        {
            Directory.CreateDirectory(Path.GetDirectoryName(_jsonPath) ?? AppDomain.CurrentDomain.BaseDirectory);
            _repo.Save(cleaned);
            DialogResult = true;
        }
        catch (Exception ex)
        {
            MessageBox.Show(this, $"Не удалось сохранить laws.json.\n\n{ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
        }
    }

    private void CancelButton_OnClick(object sender, RoutedEventArgs e)
    {
        DialogResult = false;
    }

    public sealed class LawItemEditorRow
    {
        public static readonly string[] SeverityOptions = ["low", "dangerous", "high"];

        public string Article { get; set; } = "";
        public string Title { get; set; } = "";
        public string Description { get; set; } = "";
        public string Severity { get; set; } = "dangerous";
        public int Bail { get; set; }

        public static LawItemEditorRow From(LawItem it) => new()
        {
            Article = it.Article,
            Title = it.Title,
            Description = it.Description,
            Severity = it.Severity,
            Bail = it.Bail
        };

        public LawItem ToModel() => new()
        {
            Article = (Article ?? string.Empty).Trim(),
            Title = (Title ?? string.Empty).Trim(),
            Description = (Description ?? string.Empty).Trim(),
            Severity = LawsRepository.NormalizeSeverity(Severity),
            Bail = Bail
        };
    }
}
