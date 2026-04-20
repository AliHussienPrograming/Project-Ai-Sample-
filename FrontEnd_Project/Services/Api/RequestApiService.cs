using System.Net.Http;
using System.Net.Http.Json;
using FrontEnd_Project.DTOs;
using FrontEnd_Project.Services.Interfaces;

namespace FrontEnd_Project.Services.Api;

public class RequestApiService : IRequestApiService
{
    private readonly HttpClient _httpClient;

    public RequestApiService(HttpClient httpClient)
    {
        _httpClient = httpClient;
    }

    public async Task<IReadOnlyList<RequestDto>> GetAllAsync()
    {
        var result = await _httpClient.GetFromJsonAsync<List<RequestDto>>("api/requests");
        return result ?? new List<RequestDto>();
    }
}

