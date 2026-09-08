package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


/**
 * EditPolygonControl
 * 
 * Verantwortlich f�r das Zeichnen eines Polygons
 * Als "Unterlage" wird ein GlassPane verwendet.
 *
 * @version $Revision: 1.15 $
 **/

public class EditPolygonControl extends GlassPaneControlStrategy {
    private boolean start = true;
    private Point startPoint;
    private final static int HALF_AREA_WIDTH = 5;
	
    public EditPolygonControl( Widget source ) {
        super( source );
        grabGlassPane();
    }

    public void mousePressed( MouseEvent e ) {
        boolean right_btn = (e.getModifiers()&MouseEvent.BUTTON3_MASK)!=0;
        boolean left_btn = (e.getModifiers()&MouseEvent.BUTTON1_MASK)!=0;
        if ( right_btn || e.isPopupTrigger() )
            rightMouseButtonPressed( e );
        else
            leftMouseButtonPressed( e );
    }
    
    protected void leftMouseButtonPressed( MouseEvent e ) {
        if ( getSource() instanceof Widget ) {
            Widget w = getSource();
            Point p = panelPosition( e.getPoint() );
            //Polygon beenden, wenn Punkt nahe dem Startpunkt liegt...
            if ( startPoint != null ) {
                Rectangle startPointArea = new Rectangle( startPoint.x - HALF_AREA_WIDTH,
                                                          startPoint.y - HALF_AREA_WIDTH,
                                                          2 * HALF_AREA_WIDTH,
                                                          2 * HALF_AREA_WIDTH );
                if ( startPointArea.contains(p) ) {
                    //* Vormals wurde hier einfach der letzte �ber den ersten Punkt gelegt:
                    //Command cmd = new ReplaceVertexCommand( w.getModel(), startPoint, -1 );
                    //cmd.execute( null );
                    //* Wir l�schen den letzten Punkt und schliessen stattdessen den Pfad
                    //* (zum L�schen w�re vielleicht ein ClearVertexCommand angebracht):
                    //---
                    WidgetModel wm = w.getModel();
                    int num = wm.getInt( TransformWidgetBase.NUMBER_OF_POINTS ) - 1;
                    if ( num > 0 ) {
                        wm.beginTransaction();
                        wm.remove( "p0" + num );
                        wm.setInt( TransformWidgetBase.ATTR_ISCLOSED, 1 );
                        wm.setInt( TransformWidgetBase.NUMBER_OF_POINTS, num );
                        wm.endTransaction();
                    }
                    //---
                    rightMouseButtonPressed( e );
                    return;
                }
            }
            //...ansonsten neuen PolygonPunkt erzeugen:
            Command cmd = new AddVertexCommand( w.getModel(), p );
            cmd.execute( null );
        }
    }

    protected void rightMouseButtonPressed( MouseEvent e ) {
        if ( getSource() instanceof Widget ) {
            Widget w = getSource();
            releaseGlassPane();
            //Rotationszentrum:
            Point rot = new Point( (int) ( w.getX() + 0.5 * w.getWidth() ),
                                   (int) ( w.getY() + 0.5 * w.getHeight() ) );
            Command cmd = new SetRotatePointCommand( w.getModel(), rot );
            cmd.execute( null );
        }
    }

    public void mouseMoved( MouseEvent e ) {
        if ( getSource() instanceof TransformWidgetBase ) {
            Widget w = getSource();
            Point p = panelPosition( e.getPoint() );
            if ( start ) {
                //Erster Punkt des Polygons (fest):
                Command cmd = new AddVertexCommand( w.getModel(), p );
                cmd.execute( null );
                //Zweiter Punkt des Polygons (beweglich):
                cmd = new AddVertexCommand( w.getModel(), p );
                cmd.execute( null );
                start = false;
                startPoint = new Point( p );
            }
            else {
                Command cmd = new ReplaceVertexCommand( w.getModel(), p, -1 );
                cmd.execute( null );
            }
        }
    }

    public void mouseDragged( MouseEvent e ) {
    }

    public void mouseReleased( MouseEvent e ) {
    }       	
}
