import json, math, datetime
from zoneinfo import ZoneInfo
R=math.pi/180
def sun(jd):
    D=jd-2451545.0; g=(357.529+0.98560028*D)%360; q=(280.459+0.98564736*D)%360
    L=(q+1.915*math.sin(g*R)+0.020*math.sin(2*g*R))%360; e=23.439-0.00000036*D
    RA=math.atan2(math.cos(e*R)*math.sin(L*R),math.cos(L*R))/R/15
    dec=math.asin(math.sin(e*R)*math.sin(L*R))/R; eqt=q/15-(RA%24)
    eqt=(eqt+12)%24-12
    return dec,eqt
def asr_minutes(y,m,d,lat,lng,zone,f):
    dt=datetime.datetime(y,m,d,12,tzinfo=ZoneInfo(zone)); off=dt.utcoffset().total_seconds()/3600
    jd=367*y-int(7*(y+int((m+9)/12))/4)+int(275*m/9)+d+1721013.5  # 0h UT
    t=12-off  # approx UT of noon
    for _ in range(3):
        dec,eqt=sun(jd+t/24)
        noon=12-lng/15-eqt  # UT
        a=-math.atan(1/(f+math.tan(abs(lat-dec)*R)))/R
        ang=-a  # altitude positive
        alt=math.atan(1/(f+math.tan(abs(lat-dec)*R)))/R
        H=math.acos((math.sin(alt*R)-math.sin(lat*R)*math.sin(dec*R))/(math.cos(lat*R)*math.cos(dec*R)))/R/15
        t=noon+H
    return (t+off)*60
