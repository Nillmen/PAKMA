package de.uniwuerzburg.physik.pakma.pme;

import java.util.Vector;

import de.uniwuerzburg.physik.pakma.model.*;



/**
 * Ein ConnectionVector beinhaltet als wm das WidgetModel von dem eine
 * Verbindung ausgeht ("from") als ToCV einen Vector mit allen Models
 * zu denen eine Verbindung von wm mit ihnen als EndModels besteht ("to")
 **/

public class PMConnectionVector {
    public WidgetModel wm;
    public Vector ToCV = new Vector();
    public Vector ListOfDependents1 = new Vector();
    public Vector ListOfDependents2 = new Vector();
    public Vector ListOfDependents3 = new Vector();
    public Vector ListOfDependents4 = new Vector();

    public PMConnectionVector() {
    }

    public PMConnectionVector( WidgetModel wm ) {
        this.wm = wm;
    }

    public PMConnectionVector( WidgetModel wm, Vector v ) {
        this.wm = wm;
        this.ToCV = v;
    }

    public void setWM( WidgetModel wm ) {
        this.wm = wm;
    }

    public WidgetModel getWM() {
        return	this.wm;
    }

    public void setToCV( Vector v ) {
        this.ToCV = v;
    }

    public Vector getToCV() {
        return ToCV;
    }

    public boolean WMis( WidgetModel wm ) {
        return wm==this.wm;
    }

    public boolean ToCVcontains( WidgetModel wm ) {
        for ( int a = 0; a<ToCV.size(); a++ ) {
            WidgetModel wmTest = (WidgetModel)ToCV.get( a );
            if ( wmTest == wm )
                return true;
        }
        return false;
    }
}
