using Api_Project.Business.Interfaces;
using Api_Project.DataAccess.Interfaces;
using Api_Project.DTOs.Requests;

namespace Api_Project.Business.Services;

public class RequestService : IRequestService
{
    private readonly IRequestRepository _repository;

    public RequestService(IRequestRepository repository)
    {
        _repository = repository;
    }

    public async Task<IReadOnlyList<RequestListItemDto>> GetAllAsync()
    {
        var items = await _repository.GetAllAsync();

        return items.Select(x => new RequestListItemDto
        {
            Id = x.Id,
            ContainerId = x.ContainerId,
            AreaName = x.AreaName,
            RequestDate = x.RequestDate,
            Status = x.Status,
            EstimatedWeightKg = x.EstimatedWeightKg
        }).ToList();
    }
}
