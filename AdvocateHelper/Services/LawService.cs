using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Threading.Tasks;
using AdvocateHelper.Models;

namespace AdvocateHelper.Services
{
    public class LawService
    {
        private const string FileName = "laws.json";
        private List<Law> _laws;

        public LawService()
        {
            _laws = new List<Law>();
            LoadLaws();
        }

        public void LoadLaws()
        {
            if (File.Exists(FileName))
            {
                try
                {
                    string json = File.ReadAllText(FileName);
                    _laws = JsonSerializer.Deserialize<List<Law>>(json);
                }
                catch (Exception ex)
                {
                    // Handle or log error
                    Console.WriteLine($"Error loading laws: {ex.Message}");
                    _laws = new List<Law>();
                }
            }
            else
            {
                _laws = new List<Law>();
            }
        }

        public void SaveLaws()
        {
            try
            {
                var options = new JsonSerializerOptions { WriteIndented = true };
                string json = JsonSerializer.Serialize(_laws, options);
                File.WriteAllText(FileName, json);
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error saving laws: {ex.Message}");
            }
        }

        public List<Law> GetAllLaws()
        {
            return _laws;
        }

        public Law GetLawByArticle(string article)
        {
            return _laws.FirstOrDefault(l => l.Article.Equals(article, StringComparison.OrdinalIgnoreCase));
        }

        public List<Law> GetLawsByArticles(IEnumerable<string> articles)
        {
            var result = new List<Law>();
            foreach (var art in articles)
            {
                var law = GetLawByArticle(art);
                if (law != null)
                {
                    result.Add(law);
                }
            }
            return result;
        }

        public void AddOrUpdateLaw(Law law)
        {
            var existing = GetLawByArticle(law.Article);
            if (existing != null)
            {
                _laws.Remove(existing);
            }
            _laws.Add(law);
            // Sort by article number ideally, but simple add is fine for now
            _laws = _laws.OrderBy(l => l.Article).ToList();
            SaveLaws();
        }
        
        public void DeleteLaw(string article)
        {
            var existing = GetLawByArticle(article);
            if (existing != null)
            {
                _laws.Remove(existing);
                SaveLaws();
            }
        }
    }
}