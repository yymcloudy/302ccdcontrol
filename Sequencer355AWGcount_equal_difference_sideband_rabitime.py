
def generate_duration(start_t, end_t, n, pump_t):#start_t 为初始的红边带时间, end_t 为末态红边带时间， n为序列次数, pump_t是pumping时
    duration = ()
    deta = (end_t - start_t)/(n-1)
    for i in range(n):
        duration = duration + ((start_t + i * deta,), (1,), (pump_t,), (1,), (start_t + i * deta,), (1,), (pump_t,), (1,))

    return duration

if __name__ == '__main__':
    duration=generate_duration(10, 30, 30, 10)
    print(duration)
