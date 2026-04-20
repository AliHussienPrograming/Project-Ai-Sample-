using FrontEnd_Project.MVVM.Base;

namespace FrontEnd_Project.MVVM.ViewModels;

public class MainViewModel : ObservableObject
{
    public MainViewModel(ContainerListViewModel containers, RequestListViewModel requests)
    {
        Containers = containers;
        Requests = requests;
    }

    public ContainerListViewModel Containers { get; }
    public RequestListViewModel Requests { get; }
}
