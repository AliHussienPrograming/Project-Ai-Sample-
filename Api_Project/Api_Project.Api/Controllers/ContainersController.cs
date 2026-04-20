using Api_Project.Business.Interfaces;
using Microsoft.AspNetCore.Mvc;

namespace Api_Project.Api.Controllers;

[ApiController]
[Route("api/containers")]
public class ContainersController : ControllerBase
{
    private readonly IContainerService _service;

    public ContainersController(IContainerService service)
    {
        _service = service;
    }

    [HttpGet]
    public async Task<IActionResult> GetAll()
    {
        var result = await _service.GetAllAsync();
        return Ok(result);
    }
}
