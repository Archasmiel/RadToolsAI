$('.card-hover').hover(function() {
    $(this).addClass('shadow-lg').css('transition', 'all 0.3s ease-in-out');
}, function() {
    $(this).removeClass('shadow-lg');
});

