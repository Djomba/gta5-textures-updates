using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using AdvocateHelper.Models;
using Newtonsoft.Json;

namespace AdvocateHelper.Services
{
    public class LawService
    {
        private List<Law> _laws = new List<Law>();
        private readonly string _dataPath;

        public LawService()
        {
            _dataPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "laws.json");
            LoadLaws();
        }

        public void LoadLaws()
        {
            try
            {
                if (File.Exists(_dataPath))
                {
                    var json = File.ReadAllText(_dataPath);
                    _laws = JsonConvert.DeserializeObject<List<Law>>(json) ?? new List<Law>();
                }
                else
                {
                    // Создаем файл с тестовыми данными
                    CreateDefaultLaws();
                }
            }
            catch (Exception ex)
            {
                System.Windows.MessageBox.Show($"Ошибка загрузки законов: {ex.Message}", "Ошибка", 
                    System.Windows.MessageBoxButton.OK, System.Windows.MessageBoxImage.Error);
                CreateDefaultLaws();
            }
        }

        public void SaveLaws()
        {
            try
            {
                var json = JsonConvert.SerializeObject(_laws, Formatting.Indented);
                File.WriteAllText(_dataPath, json);
            }
            catch (Exception ex)
            {
                System.Windows.MessageBox.Show($"Ошибка сохранения законов: {ex.Message}", "Ошибка", 
                    System.Windows.MessageBoxButton.OK, System.Windows.MessageBoxImage.Error);
            }
        }

        private void CreateDefaultLaws()
        {
            _laws = new List<Law>
            {
                new Law
                {
                    Article = "17.1",
                    Title = "Мелкое хулиганство",
                    Description = "Нецензурная брань в общественных местах, оскорбительное приставание к гражданам и другие действия, демонстрирующие неуважение к обществу.",
                    Severity = "low",
                    SeverityLabel = "[Менее опасен]",
                    Bail = 2000
                },
                new Law
                {
                    Article = "17.2",
                    Title = "Нарушение общественного порядка",
                    Description = "Действия, нарушающие общественный порядок и спокойствие граждан, создающие угрозу безопасности окружающих.",
                    Severity = "low",
                    SeverityLabel = "[Менее опасен]",
                    Bail = 3000
                },
                new Law
                {
                    Article = "17.3",
                    Title = "Угон транспортного средства",
                    Description = "Незаконное завладение чужим транспортным средством без согласия собственника с целью временного использования или хищения.",
                    Severity = "dangerous",
                    SeverityLabel = "[Опасен]",
                    Bail = 5000
                },
                new Law
                {
                    Article = "17.6",
                    Title = "Незаконное хранение оружия",
                    Description = "Хранение огнестрельного оружия, боеприпасов или взрывчатых веществ без соответствующей лицензии или разрешения.",
                    Severity = "high",
                    SeverityLabel = "[Более опасен]",
                    Bail = 15000
                }
            };
            SaveLaws();
        }

        public Law? GetLawByArticle(string article)
        {
            return _laws.FirstOrDefault(l => l.Article.Equals(article.Trim(), StringComparison.OrdinalIgnoreCase));
        }

        public List<Law> GetLawsByArticles(string articlesInput)
        {
            var articles = articlesInput
                .Split(new[] { ',', ' ', '\t', '\n' }, StringSplitOptions.RemoveEmptyEntries)
                .Select(a => a.Trim())
                .Where(a => !string.IsNullOrEmpty(a))
                .ToList();

            var result = new List<Law>();
            foreach (var article in articles)
            {
                var law = GetLawByArticle(article);
                if (law != null)
                {
                    result.Add(law);
                }
            }

            return result;
        }

        public List<Law> GetAllLaws()
        {
            return _laws.ToList();
        }

        public void AddLaw(Law law)
        {
            var existing = _laws.FirstOrDefault(l => l.Article == law.Article);
            if (existing != null)
            {
                _laws.Remove(existing);
            }
            _laws.Add(law);
            SaveLaws();
        }

        public void DeleteLaw(string article)
        {
            var law = _laws.FirstOrDefault(l => l.Article == article);
            if (law != null)
            {
                _laws.Remove(law);
                SaveLaws();
            }
        }

        public void UpdateLaw(Law law)
        {
            var existing = _laws.FirstOrDefault(l => l.Article == law.Article);
            if (existing != null)
            {
                var index = _laws.IndexOf(existing);
                _laws[index] = law;
                SaveLaws();
            }
        }
    }
}
