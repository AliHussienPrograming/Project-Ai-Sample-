using Api_Project.DTO.Requests;

namespace Api_Project.Business.Interfaces;

public interface IRequestService
{
    Task<IReadOnlyList<RequestListItemDto>> GetAllAsync();
}
