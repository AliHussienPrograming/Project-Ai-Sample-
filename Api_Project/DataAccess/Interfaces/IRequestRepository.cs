using Api_Project.Models.Entities;

namespace Api_Project.DataAccess.Interfaces;

public interface IRequestRepository
{
    Task<IReadOnlyList<Request>> GetAllAsync();
}
