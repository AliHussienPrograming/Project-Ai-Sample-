namespace Api_Project.Models.Entities;

public class Container
{
    public int Id { get; set; }
    public string Code { get; set; } = string.Empty;
    public string AreaName { get; set; } = string.Empty;
    public decimal CapacityKg { get; set; }
    public decimal FillPercent { get; set; }
}
