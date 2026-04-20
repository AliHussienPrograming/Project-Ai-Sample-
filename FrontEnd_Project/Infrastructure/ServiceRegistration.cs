using System.Net.Http;
using FrontEnd_Project.Services.Api;
using FrontEnd_Project.Services.Interfaces;
using FrontEnd_Project.MVVM.ViewModels;
using Microsoft.Extensions.DependencyInjection;

namespace FrontEnd_Project.Infrastructure;

public static class ServiceRegistration
{
    public static IServiceCollection AddSampleFrontEndServices(this IServiceCollection services)
    {
        services.AddSingleton(new HttpClient
        {
            BaseAddress = new Uri("http://localhost:5085/")
        });

        services.AddSingleton<IContainerApiService, ContainerApiService>();
        services.AddSingleton<IRequestApiService, RequestApiService>();

        services.AddTransient<ContainerListViewModel>();
        services.AddTransient<RequestListViewModel>();
        services.AddTransient<MainViewModel>();
        services.AddTransient<MainWindow>();

        return services;
    }
}


