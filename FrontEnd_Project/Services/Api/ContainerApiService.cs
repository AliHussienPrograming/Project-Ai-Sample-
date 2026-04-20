using System.Net.Http;
using System.Net.Http.Json;
using FrontEnd_Project.DTOs;
using FrontEnd_Project.Services.Interfaces;

namespace FrontEnd_Project.Services.Api;

public class ContainerApiService : IContainerApiService
{
    private readonly HttpClient _httpClient;

    public ContainerApiService(HttpClient httpClient)
    {
        _httpClient = httpClient;
    }

    public async Task<IReadOnlyList<ContainerDto>> GetAllAsync()
    {
        var result = await _httpClient.GetFromJsonAsync<List<ContainerDto>>("api/containers");
        return result ?? new List<ContainerDto>();
    }
}

