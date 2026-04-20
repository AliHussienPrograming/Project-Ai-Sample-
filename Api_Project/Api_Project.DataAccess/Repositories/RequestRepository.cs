using Api_Project.DataAccess.Context;
using Api_Project.DataAccess.Interfaces;
using Api_Project.Models.Entities;
using Microsoft.EntityFrameworkCore;

namespace Api_Project.DataAccess.Repositories;

public class RequestRepository : IRequestRepository
{
    private readonly SampleAppDbContext _context;

    public RequestRepository(SampleAppDbContext context)
    {
        _context = context;
    }

    public async Task<IReadOnlyList<Request>> GetAllAsync()
    {
        return await _context.Requests
            .AsNoTracking()
            .OrderByDescending(x => x.RequestDate)
            .ToListAsync();
    }
}
