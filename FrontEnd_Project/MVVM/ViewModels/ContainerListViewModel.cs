using System.Collections.ObjectModel;
using FrontEnd_Project.DTOs;
using FrontEnd_Project.MVVM.Base;
using FrontEnd_Project.Services.Interfaces;

namespace FrontEnd_Project.MVVM.ViewModels;

public class ContainerListViewModel : ObservableObject
{
    private readonly IContainerApiService _service;
    private string _statusMessage = "Ready";

    public ContainerListViewModel(IContainerApiService service)
    {
        _service = service;
        RefreshCommand = new RelayCommand(async () => await LoadAsync());
    }

    public ObservableCollection<ContainerDto> Items { get; } = new();
    public RelayCommand RefreshCommand { get; }

    public string StatusMessage
    {
        get => _statusMessage;
        set => SetProperty(ref _statusMessage, value);
    }

    public async Task LoadAsync()
    {
        try
        {
            StatusMessage = "Loading containers from API...";
            var items = await _service.GetAllAsync();
            Items.Clear();
            foreach (var item in items)
            {
                Items.Add(item);
            }
            StatusMessage = $"Loaded {Items.Count} containers.";
        }
        catch (Exception ex)
        {
            StatusMessage = $"Container load failed: {ex.Message}";
        }
    }
}
