//
//  ResizeMultiVectorControl.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu May 15 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;

public class ResizeMultiVectorControl extends WidgetDesignControl {
    private int hotSpot;
    private Command savedPos;
    private Widget prototype;
    private Point from = null;
    private Point to = null;

    public int getHotSpot() {
        return hotSpot;
    }

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( getOrigin()!=null && e.getSource() instanceof WidgetModifier ) {
            WidgetModifier wm = (WidgetModifier)e.getSource();
            hotSpot = wm.getHotSpot( e.getX(), e.getY() );
            getOrigin().translate( (int)wm.getX(), (int)wm.getY() );
        } else
            hotSpot = WidgetModifier.SPOT_NONE;
    }

    protected Command getResizeCmd( WidgetModifier mod, Point2D from, Point2D to ) {
        return new ResizeMultiVectorCommand( mod.getModel(), from, to );
    }

    public void mouseDragged( MouseEvent e ) {
        if ( hotSpot==WidgetModifier.SPOT_NONE )
            super.mouseDragged( e );
        else if ( e.getSource() instanceof WidgetModifier ) {
            Point2D p;
            MultiVectorModifier mod = (MultiVectorModifier)e.getSource();
            Point rp = e.getPoint();
            rp.translate( (int)mod.getX(), (int)mod.getY() );
            if ( prototype==null )
                prototype = WidgetFactory.getPrototype( mod.getModel() );
            /*
             * Anfangsposition merken:
             */
            if ( savedPos==null ) {
                savedPos = getResizeCmd( mod, null, null );
                savedPos.execute( null );
            }
            /* relative �nderung der Mausposition im Vergleich zum
             * letzten Aufruf berechnen:
             */
            Point dp = new Point( rp.x-getOriginX(), rp.y-getOriginY() );
            /* jenachdem an welchem Hotspot "gezogen" wird, �ndern
             * sich Position und/oder Gr��e des
             * Modifikator-Objektes:
             */
            int spot = getHotSpot();
            if ( spot==WidgetModifier.SPOT_UPPER_LEFT || spot==WidgetModifier.SPOT_CENTER ) {
                p = mod.getFrom();
                from = new Point( (int)p.getX()+dp.x, (int)p.getY()+dp.y );
                mod.getPanel().getPlacement().convert( from );
            }
            if ( spot==WidgetModifier.SPOT_UPPER_RIGHT || spot==WidgetModifier.SPOT_CENTER ) {
                p = mod.getTo();
                to = new Point( (int)p.getX()+dp.x, (int)p.getY()+dp.y );
                mod.getPanel().getPlacement().convert( to );
            }
            if ( from!=null || to!=null ) {
                Command cmd;
                cmd = new ResizeMultiVectorCommand( mod.getModel(), from, to );
                cmd.execute( null );
                mod.getPanel().getPlacement().convert( rp );
            }
            setOrigin( rp );
        }
    }

    public void mouseReleased( MouseEvent e ) {
        if ( hotSpot==WidgetModifier.SPOT_NONE )
            super.mouseReleased( e );
        else if ( e.getSource() instanceof MultiVectorModifier ) {
            WidgetModifier mod = (WidgetModifier)e.getSource();
            if ( (from!=null || to!=null) && savedPos!=null ) {
                savedPos.undo( null );
                mod.getView().execute( getResizeCmd( mod, from, to ) );
            }
            savedPos = null;
        }
        prototype = null;
    }
}
