using System.Linq;
using System.Windows;
using System.Windows.Controls;
using AdvocateHelper.Models;
using AdvocateHelper.Services;
using System.Collections.Generic;

namespace AdvocateHelper
{
    public partial class AdminWindow : Window
    {
        private readonly LawService _lawService;

        public AdminWindow(LawService lawService)
        {
            InitializeComponent();
            _lawService = lawService;
            LoadLaws();
        }

        private void LoadLaws()
        {
            var laws = _lawService.GetAllLaws().ToList();
            LawsDataGrid.ItemsSource = laws;
        }

        private void AddLawButton_Click(object sender, RoutedEventArgs e)
        {
            var newLaw = new Law
            {
                Article = "Новая",
                Title = "Новое нарушение",
                Description = "Описание нарушения",
                Severity = "low",
                SeverityLabel = "[Менее опасен]",
                Bail = 1000
            };

            var laws = LawsDataGrid.ItemsSource as System.Collections.Generic.List<Law>;
            if (laws == null)
            {
                laws = _lawService.GetAllLaws().ToList();
                LawsDataGrid.ItemsSource = laws;
            }
            
            laws.Add(newLaw);
            LawsDataGrid.Items.Refresh();
            LawsDataGrid.SelectedItem = newLaw;
            LawsDataGrid.ScrollIntoView(newLaw);
        }

        private void DeleteLawButton_Click(object sender, RoutedEventArgs e)
        {
            if (LawsDataGrid.SelectedItem is Law selectedLaw)
            {
                var result = MessageBox.Show(
                    $"Вы уверены, что хотите удалить статью {selectedLaw.Article}?",
                    "Подтверждение удаления",
                    MessageBoxButton.YesNo,
                    MessageBoxImage.Question);

                if (result == MessageBoxResult.Yes)
                {
                    var laws = LawsDataGrid.ItemsSource as System.Collections.Generic.List<Law>;
                    if (laws != null)
                    {
                        laws.Remove(selectedLaw);
                        LawsDataGrid.Items.Refresh();
                    }
                }
            }
            else
            {
                MessageBox.Show("Выберите статью для удаления.", "Внимание", 
                    MessageBoxButton.OK, MessageBoxImage.Warning);
            }
        }

        private void SaveButton_Click(object sender, RoutedEventArgs e)
        {
            try
            {
                if (LawsDataGrid.ItemsSource == null)
                {
                    MessageBox.Show("Нет данных для сохранения.", "Внимание", 
                        MessageBoxButton.OK, MessageBoxImage.Warning);
                    return;
                }

                var laws = LawsDataGrid.ItemsSource.Cast<Law>().ToList();
                
                // Валидация
                var duplicateArticles = laws.GroupBy(l => l.Article).Where(g => g.Count() > 1).Select(g => g.Key).ToList();
                if (duplicateArticles.Any())
                {
                    MessageBox.Show($"Обнаружены дублирующиеся статьи: {string.Join(", ", duplicateArticles)}", 
                        "Ошибка валидации", MessageBoxButton.OK, MessageBoxImage.Error);
                    return;
                }
                
                // Обновляем метки тяжести на основе выбранной тяжести
                foreach (var law in laws)
                {
                    law.SeverityLabel = law.Severity switch
                    {
                        "low" => "[Менее опасен]",
                        "dangerous" => "[Опасен]",
                        "high" => "[Более опасен]",
                        _ => "[Менее опасен]"
                    };
                }

                // Сохраняем все законы
                var existingLaws = _lawService.GetAllLaws().ToList();
                foreach (var existingLaw in existingLaws)
                {
                    _lawService.DeleteLaw(existingLaw.Article);
                }
                
                foreach (var law in laws)
                {
                    _lawService.AddLaw(law);
                }

                MessageBox.Show("Изменения успешно сохранены!", "Успех", 
                    MessageBoxButton.OK, MessageBoxImage.Information);
                
                LoadLaws();
            }
            catch (System.Exception ex)
            {
                MessageBox.Show($"Ошибка при сохранении: {ex.Message}", "Ошибка", 
                    MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void CloseButton_Click(object sender, RoutedEventArgs e)
        {
            Close();
        }

        private void LawsDataGrid_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            // Можно добавить дополнительную логику при выборе строки
        }

        private void LawsDataGrid_CellEditEnding(object sender, DataGridCellEditEndingEventArgs e)
        {
            // Автоматически обновляем метку тяжести при изменении тяжести
            if (e.Column.Header?.ToString() == "Тяжесть" && e.Row.Item is Law law)
            {
                if (e.EditingElement is ComboBox comboBox)
                {
                    var severity = comboBox.SelectedItem?.ToString();
                    if (!string.IsNullOrEmpty(severity))
                    {
                        law.Severity = severity;
                        law.SeverityLabel = severity switch
                        {
                            "low" => "[Менее опасен]",
                            "dangerous" => "[Опасен]",
                            "high" => "[Более опасен]",
                            _ => "[Менее опасен]"
                        };
                        LawsDataGrid.Items.Refresh();
                    }
                }
            }
        }
    }
}
