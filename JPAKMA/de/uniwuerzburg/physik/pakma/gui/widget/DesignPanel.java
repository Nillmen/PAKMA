package de.uniwuerzburg.physik.pakma.gui.widget;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;


public class DesignPanel extends WidgetPanel {
    private final boolean DEBUG = false;

    public DesignPanel( View v, String id ) {
        super( v, id );
        if ( DEBUG ) {
            System.out.println( "DesignPanel: doubleBuffered="+isDoubleBuffered() );
        }
    }

    protected Widget createWidget( WidgetModel model ) {
        // Widget mit Controller verbinden
        Widget w = super.createWidget( model );
        if ( w!=null ) {
            ControlStrategy ctrl = w.getControl();
            w.addMouseListener( ctrl );
            w.addMouseMotionListener( ctrl );
            if ( DEBUG ) {
                EventLog.out.put( EventLog.DEBUG, this, "New widget: "
                                  +w.getClass().getName()
                                  +" named '"+w.getName()+"'" );
            }
        }
        return w;
    }

    protected void deleteWidget( Widget widget ) {
        if ( DEBUG ) {
            EventLog.out.put( EventLog.DEBUG, this, "Deleting widget: "
                              +widget.getClass().getName() );
        }
        super.deleteWidget( widget );
    }
}
