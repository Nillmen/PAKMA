//
//  SelectionManager.java
//  jpakma
//
//  Created by Stefan Schoenberger on Sat Dec 14 2002.
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;

public class SelectionManager {
    private Vector listeners = null;
    protected WidgetPanel panel;
    
    public SelectionManager( WidgetPanel panel ) {
        this.panel = panel;
    }

    public synchronized void addListener( SelectionEventListener listener ) {
        if ( listeners==null )
            listeners = new Vector();
        if ( !listeners.contains( listener ) )
            listeners.add( listener );
    }

    public synchronized void removeListener( SelectionEventListener listener ) {
        if ( listeners!=null ) {
            listeners.remove( listener );
            if ( listeners.isEmpty() )
                listeners = null;
        }
    }

    protected void fireSelectionChanged( int type ) {
        if ( listeners!=null ) {
            SelectionEvent event = new SelectionEvent( this, type );
            for ( int i=0; i<listeners.size(); i++ ) {
                SelectionEventListener l = (SelectionEventListener)listeners.get( i );
                l.selectionChanged( event );
            }
        }
    }

    public Widget getSelection() {
        return panel.getSelection();
    }

    public void clearSelection() {
        panel.setSelection( null );
        fireSelectionChanged( SelectionEvent.SELECTION_CLEAR );
    }

    /**
     * die Selection besteht derzeit nur aus einem einzigen Objekt,
     * in Zukunft wird sich das aber aendern
     **/
    public void addToSelection( WidgetModifier widget ) {
        if ( widget!=null ) {
            panel.setSelection( widget );
            fireSelectionChanged( SelectionEvent.SELECTION_ADD );
        }
    }

    public void addToSelection( WidgetModel model ) {
        Widget w = panel.getWidget( model );
        if ( w!=null && !w.isLocked() && w.isVisible() ) {
            WidgetModifier wm = w.getModifier();
            if ( wm==null ) {
                wm = w.getResizeModifier();
                panel.add( wm );
                ControlStrategy ctrl = wm.getControl();
                wm.addMouseListener( ctrl );
                wm.addMouseMotionListener( ctrl );
                panel.repaint();
            }
            addToSelection( wm );
        }
    }

    /**
     * entfernt ein Widget aus der Selection, sofern es darin enthalten
     * ist.
     **/
    public void removeFromSelection( WidgetModifier widget ) {
        if ( widget!=null ) {
            Widget sel = getSelection();
            if ( sel==widget ) {
                panel.setSelection( null );
                fireSelectionChanged( SelectionEvent.SELECTION_ADD );
            }
        }
    }

    public void removeFromSelection( WidgetModel model ) {
        Widget w = panel.getWidget( model );
        if ( w!=null )
            removeFromSelection( w.getModifier() );        
    }
}
