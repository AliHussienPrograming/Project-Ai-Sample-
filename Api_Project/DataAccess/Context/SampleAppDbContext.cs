using Api_Project.Models.Entities;
using Microsoft.EntityFrameworkCore;

namespace Api_Project.DataAccess.Context;

public class SampleAppDbContext : DbContext
{
    public SampleAppDbContext(DbContextOptions<SampleAppDbContext> options) : base(options)
    {
    }

    public DbSet<Container> Containers => Set<Container>();
    public DbSet<Request> Requests => Set<Request>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        modelBuilder.Entity<Container>(entity =>
        {
            entity.HasKey(x => x.Id);
            entity.Property(x => x.Code).HasMaxLength(50).IsRequired();
            entity.Property(x => x.AreaName).HasMaxLength(120).IsRequired();
            entity.Property(x => x.CapacityKg).HasPrecision(10, 2);
            entity.Property(x => x.FillPercent).HasPrecision(5, 2);
        });

        modelBuilder.Entity<Request>(entity =>
        {
            entity.HasKey(x => x.Id);
            entity.Property(x => x.AreaName).HasMaxLength(120).IsRequired();
            entity.Property(x => x.Status).HasMaxLength(30).IsRequired();
            entity.Property(x => x.EstimatedWeightKg).HasPrecision(10, 2);
        });
    }
}
