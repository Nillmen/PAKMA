package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BasicStroke;
import java.awt.Dimension;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.Rectangle;
import java.awt.Shape;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 *
 * SpringWidget (Feder)
 *
 *
 * @version $Revision: 1.16 $
 *
 **/
 

public class SpringWidget extends ArrowWidget {
    protected final static int DEF_NUMSEG = 5;
    protected final static int SPRING_OFFSET = 10;
    public final static String ATTR_SEGMENTS = "segments";
    protected int numSeg;
    private BasicStroke stroke = new BasicStroke( 2,
                                                  BasicStroke.CAP_ROUND,
                                                  BasicStroke.JOIN_BEVEL );

    public SpringWidget( WidgetModel model ) {
        super( model );
    }

    public SpringWidget() {
        super();
    }
    
    public PropertyDialogSheet getFusspunktSheet( PropertyDialog pd ) {
        return new SpringSheet( pd, LT( "Vector tail" ) );
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
    	super.initializeModel( wm, pos, size );
        wm.setInt( ATTR_SEGMENTS, DEF_NUMSEG );
    }

    protected void update( Observable o ) {
    	numSeg = getSegments(); 
    	super.update( o );
    }

    public void paintPath( Graphics2D g2d) {
    	//g2d.setColor( color );
    	//g2d.draw( path );
    	Shape shape = stroke.createStrokedShape( path );
    	g2d.setColor( color );
    	g2d.fill( shape );
    }

    /**
     *
     * Ermittelt aus from, to, breadth und numSeg den path f�r die Feder.
     *
     * Der Fall, da� from und to �bereinanderliegen, mu� noch abgefangen
     * werden, sonst schmei�t der Pfad eine Exception. --> OK!
     *
     * mx,my - Vektor in Richtung der Feder (L�nge 1)
     * b  - L�nge unnormierter Federvektor
     * nx,ny - Normalenvektor der Feder (L�nge breadth/2)
     *
     **/
    public Rectangle updatePath( Point2D from, Point2D to ) {
    	path.reset();
    	double x1 = from.getX();
    	double y1 = from.getY();
    	double x2 = to.getX();
    	double y2 = to.getY();
    	double mx = ( x2 - x1 );
    	double my = ( y2 - y1 );
    	double b = ( Math.sqrt( (mx) * (mx) + (my) * (my) ) );
    	mx = mx / b;
    	my = my / b;
    	double nx =  my * breadth / 2;
    	double ny = -mx * breadth / 2;
    	b = b - 2 * SPRING_OFFSET;
    	b = b / (4 * numSeg); //Halber Abstand der Federecken in Federrichtung
    	//--------------------------------------------
    	path.moveTo( (float) x1, (float) y1 );
    	path.lineTo( (float) (x1 + SPRING_OFFSET * mx),
                     (float) (y1 + SPRING_OFFSET * my) );
    	for ( int i = 0; i < numSeg; i++ ) {
            path.lineTo( (float) (x1 + SPRING_OFFSET*mx + (4*i+1)*b*mx - nx),
                         (float) (y1 + SPRING_OFFSET*my + (4*i+1)*b*my - ny) );
            path.lineTo( (float) (x1 + SPRING_OFFSET*mx + (4*i+3)*b*mx + nx),
                         (float) (y1 + SPRING_OFFSET*my + (4*i+3)*b*my + ny) );
        }
    	path.lineTo( (float) (x2 - SPRING_OFFSET * mx),
                     (float) (y2 - SPRING_OFFSET * my) );
    	path.moveTo( (float) x2, (float) y2 );
    	path.lineTo( (float) (x2 - SPRING_OFFSET * mx),
                     (float) (y2 - SPRING_OFFSET * my) );
    	//--------------------------------------------
    	//return new Rectangle( path.getBounds() );
    	Shape shape = stroke.createStrokedShape( path );
    	return new Rectangle( shape.getBounds() );
    }

    public int getSegments() {
    	return model.getInt( ATTR_SEGMENTS );
    }
}
