package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Rectangle;
import java.awt.geom.Point2D;

import de.uniwuerzburg.physik.pakma.model.*;


/**
 *
 * BarWidget (rechteckiger Balken mit Anfangs- und Endpunkt), von
 * ArrowWidget abgeleitet
 *
 * @version $Revision: 1.5 $
 * zuletzt bearbeitet von M. Suleder 21.06.2001 (Der Tag der Sonnenfinsternis)
 **/

public class BarWidget extends ArrowWidget {
    
    public BarWidget( WidgetModel model ) {
	super( model );
    }
	
    public BarWidget() {
        super();
    }

    /**
     * mx,my - Vektor in Richtung der Feder (L�nge 1)
     * b  - L�nge unnormierter Federvektor
     * nx,ny - Normalenvektor der Feder (L�nge breadth/2)
     **/
    public Rectangle updatePath( Point2D from, Point2D to ) {
    	path.reset();
    	double x1 = from.getX();
    	double y1 = from.getY();
    	double x2 = to.getX();
    	double y2 = to.getY();
    	double mx = (x2 - x1);
    	double my = (y2 - y1);
    	double b = Math.sqrt( mx*mx + my*my );
    	mx = mx / b;
    	my = my / b;
    	double nx =  my * breadth / 2;
    	double ny = -mx * breadth / 2;
    	//--------------------------------------------
        // ich habe vergeblich versucht den Sinn hinter den jetzt auskommentierten Zeilen
        // zu verstehen... die Zeilen hinter dem auskommentierten Block ersetzen diese.
        /* 
    	path.moveTo( (float) x2, (float) y2 );
    	path.lineTo( (float) (x2 - mx), (float) (y2 - my) );
    	path.moveTo( (float) x1, (float) y1 );
    	path.lineTo( (float) (x1 + mx), (float) (y1 + my) );
    	path.moveTo( (float) (x1 + mx + 0.9*nx), (float) (y1 + my + 0.9*ny) );
    	path.lineTo( (float) (x1 + mx - 0.9*nx), (float) (y1 + my - 0.9*ny) );
    	path.lineTo( (float) (x2 - mx - 0.9*nx), (float) (y2 - my - 0.9*ny) );
    	path.lineTo( (float) (x2 - mx + 0.9*nx), (float) (y2 - my + 0.9*ny) );
    	path.closePath();
        */
        path.moveTo( (float)(x1+nx), (float)(y1+ny) );
        path.lineTo( (float)(x2+nx), (float)(y2+ny) );
        path.lineTo( (float)(x2-nx), (float)(y2-ny) );
        path.lineTo( (float)(x1-nx), (float)(y1-ny) );
        path.closePath();
    	//--------------------------------------------
    	return new Rectangle( path.getBounds() );
    }
}
