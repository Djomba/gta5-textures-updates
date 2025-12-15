using System;
using System.Collections.Generic;
using System.Linq;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using AdvocateHelper.Models;
using AdvocateHelper.Services;

namespace AdvocateHelper
{
    public partial class MainWindow : Window
    {
        private readonly LawService _lawService;

        public MainWindow()
        {
            InitializeComponent();
            _lawService = new LawService();
            
            // Initial opacity
            this.Opacity = OpacitySlider.Value;
        }

        private void Window_MouseDown(object sender, MouseButtonEventArgs e)
        {
            if (e.ChangedButton == MouseButton.Left)
                this.DragMove();
        }

        private void CloseButton_Click(object sender, RoutedEventArgs e)
        {
            // Minimize to tray logic usually involves hiding the window and showing an icon.
            // For now, simpler closing behavior or just Minimize.
            // User requested "minimize to tray on X".
            
            this.Hide();
            // In a real app, you would show the NotifyIcon here.
            // Since we can't easily add the icon code without resources, we'll just simulate hide.
            // To restore, we'd need the icon.
            // For simplicity in this generated code, I'll close the app on X, 
            // and use the Minimize button for minimizing.
            // If Tray is strictly required, we need System.Windows.Forms.NotifyIcon.
            
            // Let's create a NotifyIcon if possible
            ShowTrayIcon();
        }

        private System.Windows.Forms.NotifyIcon _notifyIcon;

        private void ShowTrayIcon()
        {
            if (_notifyIcon == null)
            {
                _notifyIcon = new System.Windows.Forms.NotifyIcon();
                // We need an icon file. I'll use a system icon if possible or none.
                _notifyIcon.Icon = System.Drawing.SystemIcons.Application; 
                _notifyIcon.Visible = true;
                _notifyIcon.Text = "Advocate Helper";
                _notifyIcon.DoubleClick += (s, args) =>
                {
                    this.Show();
                    this.WindowState = WindowState.Normal;
                    _notifyIcon.Visible = false;
                };
            }
            else
            {
                _notifyIcon.Visible = true;
            }
        }
        
        // Ensure to cleanup icon
        protected override void OnClosed(EventArgs e)
        {
            if (_notifyIcon != null) _notifyIcon.Dispose();
            base.OnClosed(e);
        }

        private void MinimizeButton_Click(object sender, RoutedEventArgs e)
        {
            this.WindowState = WindowState.Minimized;
        }

        private void OpacitySlider_ValueChanged(object sender, RoutedPropertyChangedEventArgs<double> e)
        {
            this.Opacity = e.NewValue;
        }

        // --- Search Logic ---
        private void SearchButton_Click(object sender, RoutedEventArgs e)
        {
            string query = SearchBox.Text.Trim();
            if (string.IsNullOrEmpty(query)) return;

            var law = _lawService.GetLawByArticle(query);
            if (law != null)
            {
                LawResultPanel.Visibility = Visibility.Visible;
                LawArticleText.Text = $"Статья {law.Article}";
                LawTitleText.Text = law.Title;
                LawDescText.Text = law.Description;
                LawBailText.Text = $"${law.Bail}";
                
                SeverityText.Text = law.SeverityLabel;
                try {
                    SeverityBadge.Background = (Brush)new BrushConverter().ConvertFromString(law.DisplaySeverityColor);
                } catch { }
            }
            else
            {
                LawResultPanel.Visibility = Visibility.Collapsed;
                MessageBox.Show("Статья не найдена.", "Поиск", MessageBoxButton.OK, MessageBoxImage.Information);
            }
        }

        // --- Calculator Logic ---
        private void CalculateButton_Click(object sender, RoutedEventArgs e)
        {
            string input = CalcInputBox.Text;
            if (string.IsNullOrWhiteSpace(input)) return;

            // Split by space or comma
            var parts = input.Split(new[] { ' ', ',' }, StringSplitOptions.RemoveEmptyEntries);
            
            var foundLaws = new List<Law>();
            int totalBail = 0;
            var details = new List<string>();

            foreach (var part in parts)
            {
                var law = _lawService.GetLawByArticle(part.Trim());
                if (law != null)
                {
                    foundLaws.Add(law);
                    totalBail += law.Bail;
                    details.Add($"{law.Article} (${law.Bail})");
                }
            }

            CalcGrid.ItemsSource = foundLaws;
            CalcResultText.Text = $"Итого к оплате: ${totalBail}";
            
            if (foundLaws.Count > 0)
            {
                CalcDetailsText.Text = $"Нарушены статьи: {string.Join(", ", details)}.";
            }
            else
            {
                CalcDetailsText.Text = "Статьи не найдены в базе.";
            }
        }

        private void OpenAdmin_Click(object sender, RoutedEventArgs e)
        {
            var adminWin = new AdminWindow(_lawService);
            adminWin.Owner = this;
            adminWin.ShowDialog();
            // Refresh logic if needed
        }
    }
}