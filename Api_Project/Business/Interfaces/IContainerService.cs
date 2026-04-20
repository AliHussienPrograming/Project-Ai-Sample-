using Api_Project.DTOs.Containers;

namespace Api_Project.Business.Interfaces;

public interface IContainerService
{
    Task<IReadOnlyList<ContainerListItemDto>> GetAllAsync();
}
