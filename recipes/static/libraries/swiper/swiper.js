document.addEventListener('DOMContentLoaded', function () {
  const swiper = new Swiper('.swiper', {
    slidesPerView: 4,
    slidesPerGroup: 1,
    loop: true,
    spaceBetween: 10,
    centeredSlides: false,
    speed: 500,
    allowTouchMove: true,

    // Навигационные стрелки
    // navigation: {
    //   nextEl: '.swiper-button-next',
    //   prevEl: '.swiper-button-prev',
    // },

   navigation: {
      nextEl: '.custom-next',
      prevEl: '.custom-prev',
    },

    breakpoints: {
      320: {
        slidesPerView: 1.2,
        spaceBetween: 10,
        centeredSlides: true
      },
      768: {
        slidesPerView: 3,
        spaceBetween: 15,
        centeredSlides: false
      },
      1024: {
        slidesPerView: 5,
        spaceBetween: 10,
        centeredSlides: false
      }
    }
  });
});

