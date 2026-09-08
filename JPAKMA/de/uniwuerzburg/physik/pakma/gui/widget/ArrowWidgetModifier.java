package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 * ArrowWidgetModifier
 *
 * Der ArrowWidgetModifier hat zwei HotSpots, die zum Ziehen an den
 * beiden Enden der Feder dienen. Ein Mausdrag an jeder anderen Stelle
 * des Boundingrechtecks f�hrt zu einem Verschieben (Move) des
 * Objekts. Hier w�re zu �berlegen, ob man die "hei�e Zone" f�r das
 * Verschieben nicht nur auf den Streifen der Breite
 * <code>breadth</code> (siehe ArrowWidget) beschr�nkt.
 *
 * zuletzt bearbeitet von M. Suleder 21.02.2001 
 *
 * @see Widget
 * @version $Revision: 1.11 $
 **/

public class ArrowWidgetModifier extends WidgetModifier {
    public static final int HANDLE_HEIGHT = 12;		//sollte mind. 5 sein.
    public static final int HANDLE_WIDTH  = 12;		//sollte mind. 5 sein.
    public static final int X_OFFSET = HANDLE_WIDTH/2;
    public static final int Y_OFFSET = HANDLE_HEIGHT/2;
    public static final int SPOT_FROM = 1;
    public static final int SPOT_TO = 2;
    public static final Color ACTIVE_COLOR = Color.red;
    private int hotspot;
    private Point2D p1 = new Point2D.Double();
    private Point2D p2 = new Point2D.Double();
    

    public ArrowWidgetModifier( Widget widget ) {
        this( widget, Color.black );
    }
    
    public ArrowWidgetModifier( Widget widget, Color c ) {
        super( widget, c );
        setBounds( getX()-X_OFFSET, getY()-Y_OFFSET,
                   getWidth()+HANDLE_WIDTH, getHeight()+HANDLE_HEIGHT );
    }
    
    public boolean contains( int x, int y ) {
        return isLocked()?false:widget.contains( x, y );
    }
    
    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        if ( isAntiAliased ) {
            ((Graphics2D) g).setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                               RenderingHints.VALUE_ANTIALIAS_ON );
        }
        /*
        g.setColor( Color.lightGray );
        g.fillRect( 0,0,(int)getWidth(),(int)getHeight() );
        */
        //----------------------------------------
        if ( hotspot == SPOT_FROM ) g.setColor( ACTIVE_COLOR );
        else g.setColor( color );
	g.drawOval( (int) p1.getX(), (int) p1.getY(),
                    HANDLE_HEIGHT, HANDLE_WIDTH );
	g.drawOval( (int) p1.getX() + 2, (int) p1.getY() + 2,
                    HANDLE_HEIGHT - 4, HANDLE_WIDTH - 4 );
	g.setColor( Color.white );
	g.drawOval( (int) p1.getX() + 1, (int) p1.getY() + 1,
                    HANDLE_HEIGHT - 2, HANDLE_WIDTH - 2 );
	//----------------------------------------
	if ( hotspot == SPOT_TO ) g.setColor( ACTIVE_COLOR );
        else g.setColor( color );
	g.drawOval( (int) p2.getX(), (int) p2.getY(),
                    HANDLE_HEIGHT, HANDLE_WIDTH );
	g.drawOval( (int) p2.getX() + 2, (int) p2.getY() + 2,
                    HANDLE_HEIGHT - 4, HANDLE_WIDTH - 4 );
	g.setColor( Color.white );
	g.drawOval( (int) p2.getX() + 1, (int) p2.getY() + 1,
                    HANDLE_HEIGHT - 2, HANDLE_WIDTH - 2 );  
	//----------------------------------------
	g.setColor( color );
    }
    
    public int getHotSpot( int x, int y ) {
    	Rectangle rect = new Rectangle( x - HANDLE_WIDTH , y - HANDLE_HEIGHT , 2*HANDLE_WIDTH , 2*HANDLE_HEIGHT );
        //HotSpot From:
        hotspot = SPOT_FROM;
        if ( rect.contains( (int) p1.getX(), (int) p1.getY() ) ) return SPOT_FROM;
        //HotSpot To:
        hotspot = SPOT_TO;
        if ( rect.contains( (int) p2.getX(), (int) p2.getY() ) ) return SPOT_TO;
        //HotSpot None:
        hotspot = SPOT_NONE;
        return SPOT_NONE;
    }
    
    public Point2D getPoint( int pos ) {
    	Point2D pt = new Point2D.Double();
        if ( pos == SPOT_FROM ) pt = getFrom();
        if ( pos == SPOT_TO ) pt = getTo();
    	return pt;
    }
    
    public Rectangle getChildBounds( Rectangle rect ) {
        Rectangle r = new Rectangle( rect );
        r.grow( -X_OFFSET, -Y_OFFSET );
        return r;
    }

    public ControlStrategy getControl() {
        return new ArrowWidgetControl();
    }

    protected void update( Observable o ) {
    	super.update( o );
    	if ( widget instanceof ArrowWidget ) {
            Rectangle2D r = getMyBounds();
            setBounds( (int) r.getX() - X_OFFSET,
                       (int) r.getY() - Y_OFFSET,
                       (int) r.getWidth() + HANDLE_WIDTH,
                       (int) r.getHeight() + HANDLE_HEIGHT );
            p1.setLocation( getFrom() );
            p2.setLocation( getTo() );
            p1.setLocation( p1.getX() - r.getX(), p1.getY() - r.getY() );
            p2.setLocation( p2.getX() - r.getX(), p2.getY() - r.getY() );
        }
    }
    
    public Point2D getFrom() {
	return ( (ArrowWidget) widget).getFrom();
    }
    
    public Point2D getTo() {
    	return ( (ArrowWidget) widget).getTo();
    }
    
    public Rectangle2D getMyBounds() {
    	Point2D p = getFrom();
    	Rectangle2D rect = new Rectangle2D.Double();
    	rect.setRect( p.getX(), p.getY(), 0, 0 );
    	rect.add( getTo() );
    	return rect;
    }
}
