package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 * Modifier f�r TransformWidgetBase.
 * Behersscht aber bislang nur Polygone.
 * Ist f�r das Editieren von Polygonpunkten verantwortlich
 *
 * zuletzt bearbeitet von M. Suleder 30.01.2001
 *
 * @see Widget
 * @version $Revision: 1.13 $
 **/

public class EditPathModifier extends WidgetModifier {
    public final static int HANDLE_HEIGHT = 8;
    public final static int HANDLE_WIDTH = 8;
    public final static int X_OFFSET = HANDLE_WIDTH/2;
    public final static int Y_OFFSET = HANDLE_HEIGHT/2;
    public final static int POINT_LINE_DIST = 5;
    private int hotspot = -1;
    private int hotline = -1;
    
    public EditPathModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public EditPathModifier( Widget widget, Color c ) {
        super( widget, c );
        setBounds( getX()-X_OFFSET, getY()-Y_OFFSET,
                   getWidth()+HANDLE_WIDTH, getHeight()+HANDLE_HEIGHT );
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        if ( isAntiAliased ) {
            ((Graphics2D) g).setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                               RenderingHints.VALUE_ANTIALIAS_ON );
        }
        g.setColor( color );
    	WidgetModel m = widget.getModel();
    	Point2D pt;
    	if ( m.contains( TransformWidgetBase.NUMBER_OF_POINTS ) )
            for ( int i=0; i<m.getInt(TransformWidgetBase.NUMBER_OF_POINTS);
                  i++ ) {
    		pt = model.getPoint( "p0"+i );
    		if ( i == hotline ) {
                    g.setColor( Color.red );
                    Point2D pt2 = model.getPoint( "p0"+(i+1) );
                    g.drawLine( (int) ( pt.getX() - getX() ),
    				(int) ( pt.getY() - getY() ),
    				(int) ( pt2.getX() - getX() ),
    				(int) ( pt2.getY() - getY() ) );
                    g.setColor( color );
                }
    		if ( i == hotspot ) g.setColor( Color.red );
    		g.fillOval((int) ( pt.getX() - getX() - X_OFFSET ),
                           (int) ( pt.getY() - getY() - Y_OFFSET ),
                           HANDLE_WIDTH,
                           HANDLE_HEIGHT);
    		g.setColor( Color.white );
    		g.drawOval((int) ( pt.getX() - getX() - X_OFFSET ),
                           (int) ( pt.getY() - getY() - Y_OFFSET ),
                           HANDLE_WIDTH,
                           HANDLE_HEIGHT);
    		g.setColor( color );
            }
    }

    /**
     * Befindet sich x,y �ber einem Polygonpunkt?
     * @return int, aktiver Punkt
     **/
    public int getHotSpot( int x, int y ) {
        WidgetModel m = widget.getModel();
        Point2D pt;
        hotspot = - 1;
        if ( m.contains(TransformWidgetBase.NUMBER_OF_POINTS) )
            for ( int i=0; i<m.getInt(TransformWidgetBase.NUMBER_OF_POINTS);
                  i++ ) {
        	pt = model.getPoint( "p0"+i );
        	int px = (int) ( pt.getX() - getX() - X_OFFSET );
        	int py = (int) ( pt.getY() - getY() - Y_OFFSET );
        	if ( (x>px) && (x<px+HANDLE_WIDTH) 
                     && (y>py) && (y<py+HANDLE_HEIGHT) ) {
                    hotspot = i;
                    return hotspot;
                }
            }
        return hotspot;
    }

    /**
     * Befindet sich x,y �ber einer Polygonkante?
     * @return int, Punkt, von der die aktive Kante startet
     **/
    public int getHotLine( int x, int y ) {
        WidgetModel m = widget.getModel();
        hotline = - 1;
        if ( m.contains(TransformWidgetBase.NUMBER_OF_POINTS) )
            for ( int i=0; i<m.getInt(TransformWidgetBase.NUMBER_OF_POINTS)-1;
                  i++ ) {
        	Point2D pt1 = model.getPoint( "p0"+i );
        	Point2D pt2 = model.getPoint( "p0"+(i+1) );
        	Line2D line = new Line2D.Double( pt1.getX(), pt1.getY(),
                                                 pt2.getX(), pt2.getY() );
        	if ( getOrthoLine( x+getX(), y+getY(),
                                   pt1, pt2 ).intersectsLine( line ) ) {
                    hotline = i;
                    return hotline;
                }
            }
        return hotline;
    }

    /**
     * Gibt eine Strecke der L�nge 2*POINT_LINE_DIST zur�ck,
     * die senkrecht zur Strecke _p1_p2_ liegt und in
     * deren Mitte der Punkt x,y liegt.
     **/
    private Line2D getOrthoLine( int x, int y, Point2D pt1, Point2D pt2 ) {
	double nx = - ( pt2.getY() - pt1.getY() );
        double ny =   ( pt2.getX() - pt1.getX() );
        double l = Math.sqrt( nx * nx + ny * ny );
        if ( l!=0 ) {
            nx = POINT_LINE_DIST * nx / l;
            ny = POINT_LINE_DIST * ny / l;
        }
        Line2D line = new Line2D.Double(x - nx, y - ny, x + nx, y + ny);
        return line;
    }

    public Point2D getPoint( int nr ) {
    	WidgetModel m = widget.getModel();
    	if ( m.contains( "p0"+nr ) ) {
            Point2D pt = new Point2D.Double();
            pt = model.getPoint( "p0"+nr );
            return pt;
        }
    	return null;
    }

    public void setLocation( int x, int y ) {
        super.setLocation( x, y );
        widget.setLocation( x+X_OFFSET, y+Y_OFFSET );
    }

    public void setBounds( int x, int y, int w, int h ) {
        super.setBounds( x, y, w, h );
        widget.setBounds( x+X_OFFSET, y+Y_OFFSET,
                          w-HANDLE_WIDTH, h-HANDLE_HEIGHT );
    }

    public ControlStrategy getControl() {
        return new EditPathWidgetControl();
    }

    protected void update( Observable o ) {
	if ( widget instanceof TransformWidgetBase ) {
            Rectangle r = ((TransformWidgetBase)widget).getPath().getBounds();
            setBounds( (int) r.getX() - X_OFFSET,
                       (int) r.getY() - Y_OFFSET,
                       (int) r.getWidth() + HANDLE_WIDTH,
                       (int) r.getHeight() + HANDLE_HEIGHT );
        }
    }
}
