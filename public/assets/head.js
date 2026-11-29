// The kit's two head lines, as a file: the site's content security policy allows no inline script.
// The hero's words wait for motion.js (700 ms at most), and the moments' guard (2.5 s at most).
document.documentElement.classList.add('m-enter', 'mo-js');
setTimeout(() => document.documentElement.classList.add('m-enter-done'), 700);
setTimeout(() => document.documentElement.classList.add('mo-safe'), 2500);
