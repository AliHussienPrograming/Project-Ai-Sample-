using Api_Project.DataAccess.Context;
using Api_Project.Models.Entities;

namespace Api_Project.DataAccess.Seed;

public static class SampleDataSeeder
{
    public static void Seed(SampleAppDbContext context)
    {
        if (context.Containers.Any() || context.Requests.Any())
        {
            return;
        }

        var containers = new[]
        {
            new Container { Id = 1, Code = "CONT-1001", AreaName = "Karkh", CapacityKg = 800, FillPercent = 42 },
            new Container { Id = 2, Code = "CONT-1002", AreaName = "Rusafa", CapacityKg = 650, FillPercent = 71 },
            new Container { Id = 3, Code = "CONT-1003", AreaName = "Adhamiya", CapacityKg = 900, FillPercent = 33 }
        };

        var requests = new[]
        {
            new Request { Id = 1, ContainerId = 1, AreaName = "Karkh", RequestDate = DateTime.Today.AddHours(-5), Status = "Pending", EstimatedWeightKg = 210 },
            new Request { Id = 2, ContainerId = 2, AreaName = "Rusafa", RequestDate = DateTime.Today.AddHours(-3), Status = "InProcess", EstimatedWeightKg = 340 },
            new Request { Id = 3, ContainerId = 3, AreaName = "Adhamiya", RequestDate = DateTime.Today.AddHours(-1), Status = "Completed", EstimatedWeightKg = 120 }
        };

        context.Containers.AddRange(containers);
        context.Requests.AddRange(requests);
        context.SaveChanges();
    }
}
