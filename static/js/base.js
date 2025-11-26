document.addEventListener('click', function(event) {
    var isClickInside = document.getElementById('navbarResponsive').contains(event.target);
    var isMenuToggler = document.querySelector('.navbar-toggler').contains(event.target);

    if (!isClickInside && !isMenuToggler) {
        var navbar = document.getElementById('navbarResponsive');
        if (navbar.classList.contains('show')) {
            // Закрываем меню
            $('.navbar-toggler').click();
        }
    }
});