package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


/**
 * ArrowWidgetControl
 *
 * zuletzt bearbeitet von M. Suleder 21.02.2001
 * @version $Revision: 1.7 $
 **/

public class ArrowWidgetControl extends WidgetDesignControl {
    private int hotSpot;
    private Command savedPosition;
    private Point2D from;
    private Point2D to;

    protected Command getMoveCmd( WidgetModel wm, Point2D from, Point2D to ) {
        Command cmd = new ArrowWidgetCommand( wm, from, to );
        if ( cmd instanceof TransformCoordinateCommandBase )
            ( (TransformCoordinateCommandBase) cmd ).setTrafo( false );
        return cmd;
    }

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( getOrigin()!=null && e.getSource() instanceof ArrowWidgetModifier ) {
            ArrowWidgetModifier awm = (ArrowWidgetModifier) e.getSource();
            hotSpot = awm.getHotSpot( e.getX(), e.getY() );
            if ( savedPosition==null ) {
                savedPosition = getMoveCmd( awm.getModel(), null, null );
                savedPosition.execute( null );
                awm.repaint();
            }
        } else
            hotSpot = WidgetModifier.SPOT_NONE;
    }

    public void mouseDragged( MouseEvent e ) {
        if ( e.getSource() instanceof ArrowWidgetModifier ) {
            ArrowWidgetModifier awm = (ArrowWidgetModifier) e.getSource();
            WidgetModel m = awm.getModel();
            from = awm.getPoint( ArrowWidgetModifier.SPOT_FROM );
            to   = awm.getPoint( ArrowWidgetModifier.SPOT_TO );
            //Komplett verschieben:
            //Bem.: Es gibt (noch?) kein echtes Move-Command f�r Arrows
            if ( hotSpot == WidgetModifier.SPOT_NONE ) {
                Point dp = new Point( e.getX() - getOriginX(), e.getY() - getOriginY() );
                from.setLocation( from.getX() + dp.getX(), from.getY() + dp.getY() );
                to.setLocation( to.getX() + dp.getX(), to.getY() + dp.getY() );
                snapToGrid( awm, from );
                snapToGrid( awm, to );
            } else {
                //Einen Punkt �ndern:
                int ax = (int) (awm.getX() + e.getX() );
                int ay = (int) (awm.getY() + e.getY() );
                if ( hotSpot == ArrowWidgetModifier.SPOT_FROM ) {
                    from.setLocation( ax, ay );
                    snapToGrid( awm, from );
                }
                if ( hotSpot == ArrowWidgetModifier.SPOT_TO ) {
                    to.setLocation( ax, ay );
                    snapToGrid( awm, to );
                }
            }
            //�nderung ins Model schreiben:
            Command cmd;            
	    cmd = getMoveCmd( m, from, to );
            cmd.execute( null );
            //Breite ins Model schreiben:
            double b = ( (ArrowWidget) awm.getWidget() ).getBreadth();
            cmd = new ArrowParamsCommand( m, new Double( b ), null );
            cmd.execute( null );
        } else
            super.mouseDragged( e );
    }

    public void mouseMoved( MouseEvent e ) {
    	if ( e.getSource() instanceof ArrowWidgetModifier ) {
            ArrowWidgetModifier awm = (ArrowWidgetModifier) e.getSource();
            awm.getHotSpot( e.getX(), e.getY() );
            awm.repaint();
        }
    }

    public void mouseReleased( MouseEvent e ) {
        if ( getOrigin()!=null && e.getSource() instanceof ArrowWidgetModifier ) {
            ArrowWidgetModifier awm = (ArrowWidgetModifier) e.getSource();
            if ( savedPosition!=null ) {
                savedPosition.undo( null );
                awm.getView().execute( getMoveCmd( awm.getModel(), from, to ) );
                savedPosition = null;
            }
        }
    }

    protected void snapToGrid( WidgetModifier wm, Point2D p ) {
        // die Sache mit Point2D und Point ist zum Auswachsen.... dafuer sollte man ein paar
        // Sun-Entwickler skalpieren :(
        Point pp = new Point( (int)p.getX(), (int)p.getY() );
        wm.getPanel().getPlacement().convert( pp );
        p.setLocation( pp.getX(), pp.getY() );
    }
}
