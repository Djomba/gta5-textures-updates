using System;
using System.Linq;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using AdvocateHelper.Models;
using AdvocateHelper.Services;
using System.Windows.Controls;
using System.Windows.Forms;

namespace AdvocateHelper
{
    public partial class MainWindow : Window
    {
        private readonly LawService _lawService;
        private NotifyIcon? _notifyIcon;

        public MainWindow()
        {
            InitializeComponent();
            _lawService = new LawService();
            
            // Устанавливаем начальную прозрачность
            Opacity = 0.8;
            OpacitySlider.Value = 80;
            
            // Инициализируем трей
            InitializeTray();
            
            // Загружаем дату обновления
            LoadLastUpdateDate();
        }

        private void InitializeTray()
        {
            _notifyIcon = new NotifyIcon();
            _notifyIcon.Icon = System.Drawing.SystemIcons.Application;
            _notifyIcon.Text = "Адвокат Хелпер";
            _notifyIcon.Visible = true;
            _notifyIcon.DoubleClick += (s, e) => ShowWindow();
            
            var contextMenu = new System.Windows.Forms.ContextMenuStrip();
            contextMenu.Items.Add("Показать", null, (s, e) => ShowWindow());
            contextMenu.Items.Add("Выход", null, (s, e) => Close());
            _notifyIcon.ContextMenuStrip = contextMenu;
        }

        private void ShowWindow()
        {
            Show();
            WindowState = WindowState.Normal;
            Activate();
        }

        private void LoadLastUpdateDate()
        {
            try
            {
                var filePath = System.IO.Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "laws.json");
                if (System.IO.File.Exists(filePath))
                {
                    var lastWrite = System.IO.File.GetLastWriteTime(filePath);
                    LastUpdateTextBlock.Text = $"Законы актуальны на {lastWrite:dd.MM.yyyy}. Актуальную версию УК всегда можно найти на официальном форуме проекта.";
                }
                else
                {
                    LastUpdateTextBlock.Text = $"Законы актуальны на {DateTime.Now:dd.MM.yyyy}. Актуальную версию УК всегда можно найти на официальном форуме проекта.";
                }
            }
            catch
            {
                LastUpdateTextBlock.Text = $"Законы актуальны на {DateTime.Now:dd.MM.yyyy}. Актуальную версию УК всегда можно найти на официальном форуме проекта.";
            }
        }

        private void Window_MouseDown(object sender, MouseButtonEventArgs e)
        {
            if (e.ChangedButton == MouseButton.Left)
                DragMove();
        }

        private void TitleBar_MouseDown(object sender, MouseButtonEventArgs e)
        {
            if (e.ChangedButton == MouseButton.Left)
                DragMove();
        }

        private void OpacitySlider_ValueChanged(object sender, RoutedPropertyChangedEventArgs<double> e)
        {
            Opacity = e.NewValue / 100.0;
            OpacityValueTextBlock.Text = $"{(int)e.NewValue}%";
        }

        private void MinimizeButton_Click(object sender, RoutedEventArgs e)
        {
            Hide();
        }

        private void CloseButton_Click(object sender, RoutedEventArgs e)
        {
            Hide();
        }

        private void SearchButton_Click(object sender, RoutedEventArgs e)
        {
            SearchArticle();
        }

        private void ArticleSearchTextBox_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.Key == Key.Enter)
            {
                SearchArticle();
            }
        }

        private void SearchArticle()
        {
            var articleNumber = ArticleSearchTextBox.Text.Trim();
            if (string.IsNullOrEmpty(articleNumber))
            {
                ArticleNotFoundTextBlock.Visibility = Visibility.Visible;
                ArticleResultPanel.Visibility = Visibility.Collapsed;
                ArticleNotFoundTextBlock.Text = "Введите номер статьи";
                return;
            }

            var law = _lawService.GetLawByArticle(articleNumber);
            if (law == null)
            {
                ArticleNotFoundTextBlock.Visibility = Visibility.Visible;
                ArticleResultPanel.Visibility = Visibility.Collapsed;
                ArticleNotFoundTextBlock.Text = $"Статья {articleNumber} не найдена";
                return;
            }

            ArticleNotFoundTextBlock.Visibility = Visibility.Collapsed;
            ArticleResultPanel.Visibility = Visibility.Visible;

            ArticleTitleTextBlock.Text = $"Статья {law.Article}";
            ArticleDescriptionTextBlock.Text = law.Description;
            ArticleBailTextBlock.Text = $"${law.Bail}";

            // Устанавливаем цвет тяжести
            ArticleSeverityTextBlock.Text = law.SeverityLabel;
            ArticleSeverityTextBlock.Foreground = law.Severity switch
            {
                "low" => new SolidColorBrush(Color.FromRgb(16, 185, 129)), // Green
                "dangerous" => new SolidColorBrush(Color.FromRgb(245, 158, 11)), // Yellow/Orange
                "high" => new SolidColorBrush(Color.FromRgb(239, 68, 68)), // Red
                _ => new SolidColorBrush(Colors.White)
            };
        }

        private void CalculateButton_Click(object sender, RoutedEventArgs e)
        {
            var articlesInput = ArticlesInputTextBox.Text.Trim();
            if (string.IsNullOrEmpty(articlesInput))
            {
                ViolationsDataGrid.ItemsSource = null;
                TotalBailTextBlock.Text = "";
                DetailsTextBlock.Text = "";
                return;
            }

            var laws = _lawService.GetLawsByArticles(articlesInput);
            if (laws.Count == 0)
            {
                ViolationsDataGrid.ItemsSource = null;
                TotalBailTextBlock.Text = "Статьи не найдены";
                DetailsTextBlock.Text = "";
                return;
            }

            ViolationsDataGrid.ItemsSource = laws;
            var totalBail = laws.Sum(l => l.Bail);
            TotalBailTextBlock.Text = $"Итого к оплате: ${totalBail}";

            var details = string.Join(" и ", laws.Select(l => 
                $"{l.Article} ({l.Title}, ${l.Bail})"));
            DetailsTextBlock.Text = $"Нарушены статьи {details}. Общая сумма залога: ${totalBail}.";
        }

        private void CheckUpdatesButton_Click(object sender, RoutedEventArgs e)
        {
            MessageBox.Show("Функция проверки обновлений будет реализована в будущих версиях.", 
                "Обновления", MessageBoxButton.OK, MessageBoxImage.Information);
        }

        private void ContactDeveloperButton_Click(object sender, RoutedEventArgs e)
        {
            try
            {
                System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                {
                    FileName = "mailto:developer@example.com",
                    UseShellExecute = true
                });
            }
            catch
            {
                MessageBox.Show("Не удалось открыть почтовый клиент. Свяжитесь с разработчиком: developer@example.com", 
                    "Связь с разработчиком", MessageBoxButton.OK, MessageBoxImage.Information);
            }
        }

        private void AdminPanelButton_Click(object sender, RoutedEventArgs e)
        {
            var adminWindow = new AdminWindow(_lawService);
            adminWindow.Owner = this;
            adminWindow.ShowDialog();
            LoadLastUpdateDate();
        }

        private void SettingsButton_Click(object sender, RoutedEventArgs e)
        {
            AdminPanelButton_Click(sender, e);
        }

        protected override void OnClosed(EventArgs e)
        {
            _notifyIcon?.Dispose();
            base.OnClosed(e);
        }
    }
}
