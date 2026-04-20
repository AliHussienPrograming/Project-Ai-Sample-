using Api_Project.DataAccess.Context;
using Api_Project.DataAccess.Interfaces;
using Api_Project.Models.Entities;
using Microsoft.EntityFrameworkCore;

namespace Api_Project.DataAccess.Repositories;

public class ContainerRepository : IContainerRepository
{
    private readonly SampleAppDbContext _context;

    public ContainerRepository(SampleAppDbContext context)
    {
        _context = context;
    }

    public async Task<IReadOnlyList<Container>> GetAllAsync()
    {
        return await _context.Containers
            .AsNoTracking()
            .OrderBy(x => x.Id)
            .ToListAsync();
    }
}
