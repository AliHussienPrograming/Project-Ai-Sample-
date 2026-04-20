using FrontEnd_Project.DTOs;

namespace FrontEnd_Project.Services.Interfaces;

public interface IContainerApiService
{
    Task<IReadOnlyList<ContainerDto>> GetAllAsync();
}
