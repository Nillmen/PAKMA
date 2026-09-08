package de.uniwuerzburg.physik.pakma.pme;

import de.uniwuerzburg.physik.pakma.model.*;



/**
 *Container f�r WidgetModels mit Ihren Zeitindizes
 **/
public class PMWMTime {
    private WidgetModel wm;
    private int timeIndex;

    public PMWMTime() {
    }

    public PMWMTime( WidgetModel wm ) {
        this.wm = wm;
    }

    public PMWMTime( WidgetModel wm, int i ) {
        this.wm = wm;
        this.timeIndex = i;
    }

    public WidgetModel getWM() {
        return wm;
    }

    public void setWM( WidgetModel wm ) {
        this.wm = wm;
    }

    public int getTimeIndex() {
        return timeIndex;
    }

    public void setTimeIndex (int timeIndex){
        this.timeIndex = timeIndex;
    }
}
