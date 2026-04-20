using Api_Project.DTO.Containers;

namespace Api_Project.Business.Interfaces;

public interface IContainerService
{
    Task<IReadOnlyList<ContainerListItemDto>> GetAllAsync();
}
