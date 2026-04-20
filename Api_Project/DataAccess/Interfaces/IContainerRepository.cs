using Api_Project.Models.Entities;

namespace Api_Project.DataAccess.Interfaces;

public interface IContainerRepository
{
    Task<IReadOnlyList<Container>> GetAllAsync();
}
