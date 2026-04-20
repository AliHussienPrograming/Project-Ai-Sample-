using Api_Project.Business.Interfaces;
using Api_Project.DataAccess.Interfaces;
using Api_Project.DTOs.Containers;

namespace Api_Project.Business.Services;

public class ContainerService : IContainerService
{
    private readonly IContainerRepository _repository;

    public ContainerService(IContainerRepository repository)
    {
        _repository = repository;
    }

    public async Task<IReadOnlyList<ContainerListItemDto>> GetAllAsync()
    {
        var items = await _repository.GetAllAsync();

        return items.Select(x => new ContainerListItemDto
        {
            Id = x.Id,
            Code = x.Code,
            AreaName = x.AreaName,
            CapacityKg = x.CapacityKg,
            FillPercent = x.FillPercent
        }).ToList();
    }
}
