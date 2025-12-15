using System;
using System.Windows;
using System.Windows.Controls;
using AdvocateHelper.Models;
using AdvocateHelper.Services;

namespace AdvocateHelper
{
    public partial class AdminWindow : Window
    {
        private readonly LawService _lawService;
        private Law _selectedLaw;

        public AdminWindow(LawService service)
        {
            InitializeComponent();
            _lawService = service;
            RefreshGrid();
        }

        private void RefreshGrid()
        {
            LawsGrid.ItemsSource = null;
            LawsGrid.ItemsSource = _lawService.GetAllLaws();
        }

        private void LawsGrid_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (LawsGrid.SelectedItem is Law law)
            {
                _selectedLaw = law;
                TbArticle.Text = law.Article;
                TbTitle.Text = law.Title;
                TbDesc.Text = law.Description;
                TbBail.Text = law.Bail.ToString();

                foreach (ComboBoxItem item in CbSeverity.Items)
                {
                    if (item.Content.ToString() == law.Severity)
                    {
                        CbSeverity.SelectedItem = item;
                        break;
                    }
                }
            }
        }

        private void Save_Click(object sender, RoutedEventArgs e)
        {
            if (string.IsNullOrWhiteSpace(TbArticle.Text)) return;
            if (!int.TryParse(TbBail.Text, out int bail))
            {
                MessageBox.Show("Некорректная сумма залога");
                return;
            }

            var severityItem = CbSeverity.SelectedItem as ComboBoxItem;
            string severity = severityItem?.Content.ToString() ?? "low";
            string label = severityItem?.Tag?.ToString() ?? "[Менее опасен]";

            var law = new Law
            {
                Article = TbArticle.Text.Trim(),
                Title = TbTitle.Text.Trim(),
                Description = TbDesc.Text.Trim(),
                Severity = severity,
                SeverityLabel = label,
                Bail = bail
            };

            _lawService.AddOrUpdateLaw(law);
            RefreshGrid();
            ClearForm();
            MessageBox.Show("Сохранено!");
        }

        private void Delete_Click(object sender, RoutedEventArgs e)
        {
            if (_selectedLaw != null)
            {
                if (MessageBox.Show($"Удалить статью {_selectedLaw.Article}?", "Подтверждение", MessageBoxButton.YesNo) == MessageBoxResult.Yes)
                {
                    _lawService.DeleteLaw(_selectedLaw.Article);
                    RefreshGrid();
                    ClearForm();
                }
            }
        }

        private void Clear_Click(object sender, RoutedEventArgs e)
        {
            ClearForm();
        }

        private void ClearForm()
        {
            _selectedLaw = null;
            TbArticle.Text = "";
            TbTitle.Text = "";
            TbDesc.Text = "";
            TbBail.Text = "";
            CbSeverity.SelectedIndex = 0;
            LawsGrid.SelectedItem = null;
        }
    }
}