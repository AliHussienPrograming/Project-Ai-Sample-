using System.Windows;
using FrontEnd_Project.MVVM.ViewModels;

namespace FrontEnd_Project;

public partial class MainWindow : Window
{
    public MainWindow(MainViewModel viewModel)
    {
        InitializeComponent();
        DataContext = viewModel;
        Loaded += async (_, _) =>
        {
            await viewModel.Containers.LoadAsync();
            await viewModel.Requests.LoadAsync();
        };
    }
}
