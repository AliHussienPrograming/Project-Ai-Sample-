using Api_Project.Business.Interfaces;
using Api_Project.Business.Services;
using Api_Project.DataAccess.Context;
using Api_Project.DataAccess.Interfaces;
using Api_Project.DataAccess.Repositories;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace Api_Project.Business.Modules;

public static class ServiceModule
{
    public static IServiceCollection AddSampleModules(this IServiceCollection services)
    {
        services.AddDbContext<SampleAppDbContext>(options =>
            options.UseInMemoryDatabase("SampleArchitectureDb"));

        services.AddScoped<IContainerRepository, ContainerRepository>();
        services.AddScoped<IRequestRepository, RequestRepository>();

        services.AddScoped<IContainerService, ContainerService>();
        services.AddScoped<IRequestService, RequestService>();

        return services;
    }
}
