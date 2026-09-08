package de.uniwuerzburg.physik.pakma.measle.dev;

public interface DeviceListener {
    public void measurementEvent( DeviceEvent ev );
    public void connectEvent( DeviceEvent ev );
    public void disconnectEvent( DeviceEvent ev );
}

class DeviceEvent {
}
