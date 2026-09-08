//
//  MoveChainVectorControl.java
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

public class MoveChainVectorControl extends WidgetDesignControl {
    private int hotSpot;
    private Command savedPos;
    private Widget prototype;
    private Point pos = null;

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

    protected Command getMoveCmd( WidgetModifier mod, Point2D pos ) {
        return new MoveChainVectorCommand( mod.getModel(), pos );
    }

    public void mouseDragged( MouseEvent e ) {
        if ( hotSpot==WidgetModifier.SPOT_NONE )
            super.mouseDragged( e );
        else if ( e.getSource() instanceof WidgetModifier ) {
            Point2D p;
            ChainVectorModifier mod = (ChainVectorModifier)e.getSource();
            Point rp = e.getPoint();
            rp.translate( (int)mod.getX(), (int)mod.getY() );
            if ( prototype==null )
                prototype = WidgetFactory.getPrototype( mod.getModel() );
            /*
             * Anfangsposition merken:
             */
            if ( savedPos==null ) {
                savedPos = getMoveCmd( mod, (Point2D)null );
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
            if ( spot==WidgetModifier.SPOT_CENTER ) {
                p = mod.getPos();
                pos = new Point( (int)p.getX()+dp.x, (int)p.getY()+dp.y );
                mod.getPanel().getPlacement().convert( pos );
                mod.getPanel().getPlacement().convert( rp );
            } else
                pos = null;
            if ( pos!=null ) {
                Command cmd;
                cmd = getMoveCmd( mod, pos );
                cmd.execute( null );
            }
            setOrigin( rp );
        }
    }

    public void mouseReleased( MouseEvent e ) {
        if ( hotSpot==WidgetModifier.SPOT_NONE )
            super.mouseReleased( e );
        else if ( e.getSource() instanceof ChainVectorModifier ) {
            WidgetModifier mod = (WidgetModifier)e.getSource();
            if ( pos!=null && savedPos!=null ) {
                savedPos.undo( null );
                mod.getView().execute( getMoveCmd( mod, pos ) );
            }
            savedPos = null;
        }
        prototype = null;
    }
}
