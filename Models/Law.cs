using System;

namespace AdvocateHelper.Models
{
    public class Law
    {
        public string Article { get; set; } = string.Empty;
        public string Title { get; set; } = string.Empty;
        public string Description { get; set; } = string.Empty;
        public string Severity { get; set; } = "low"; // "low", "dangerous", "high"
        public string SeverityLabel { get; set; } = "[Менее опасен]";
        public int Bail { get; set; }
    }
}
