using Api_Project.DTOs.Requests;

namespace Api_Project.Business.Interfaces;

public interface IRequestService
{
    Task<IReadOnlyList<RequestListItemDto>> GetAllAsync();
}
