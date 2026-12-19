#include <sys/resource.h>
#include <stdint.h>
int64_t bench_cpu_us(void) {
    struct rusage usage;
    if (getrusage(RUSAGE_SELF, &usage)) return -1;
    return (int64_t)usage.ru_utime.tv_sec*1000000+usage.ru_utime.tv_usec+
           (int64_t)usage.ru_stime.tv_sec*1000000+usage.ru_stime.tv_usec;
}
int64_t bench_peak_rss_bytes(void) {
    struct rusage usage;
    if (getrusage(RUSAGE_SELF, &usage)) return -1;
#ifdef __APPLE__
    return usage.ru_maxrss;
#else
    return (int64_t)usage.ru_maxrss*1024;
#endif
}
