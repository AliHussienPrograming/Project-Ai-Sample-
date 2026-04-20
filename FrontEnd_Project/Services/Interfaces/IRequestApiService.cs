using FrontEnd_Project.DTOs;

namespace FrontEnd_Project.Services.Interfaces;

public interface IRequestApiService
{
    Task<IReadOnlyList<RequestDto>> GetAllAsync();
}
