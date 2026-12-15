import zipfile


def feed(path):
    with zipfile.ZipFile(path, "w") as z:
        for n, body in dict(
            agency="agency_timezone\nAmerica/New_York",
            routes="route_id\nr",
            stops="stop_id\na\nb",
            trips="trip_id,route_id,service_id\nt,r,s",
            stop_times="trip_id,stop_id,stop_sequence,arrival_time,departure_time\nt,a,1,24:15:00,24:15:00\nt,b,2,24:40:00,24:40:00",
            calendar_dates="service_id,date,exception_type\ns,20261213,1\ns,20261214,2",
        ).items():
            z.writestr(n + ".txt", body)
    return path
