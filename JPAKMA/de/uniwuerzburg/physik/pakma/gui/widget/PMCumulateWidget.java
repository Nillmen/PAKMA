package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.Polygon;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
 * @version $Revision: 1.14 $
 **/
public class PMCumulateWidget extends PMWidget {

    public PMCumulateWidget() {
        super();
        setOpaque( false );				
    }

    public PMCumulateWidget( WidgetModel model ) {
        super( model );
        setOpaque( false );	
    }

    public String getPreferredName () {
    	return "S";
    }

    protected void update( Observable o ) {
        super.update( o );
        String toolTip = "d"+model.getDisplayName()
            +" := "+model.getString( ATTR_FORMULA );
        if ( toolTip!=getToolTipText() )
            setToolTipText( toolTip );							
    }

    /**
     *  Gibt die Dimension der bevorzugten Gr��e zur�ck
     **/
    public Dimension getPreferredSize( int size ) {
        switch ( size ) {
            case 1: return new Dimension( 102, 54 );
            case 2: return new Dimension( 153, 81 );
        }
        return new Dimension( 68, 36 );
    }

    /**
     *  Gibt den Eigenschaftsdialog zur�ck
     **/
    public AbstractDialog getPropertyDialog () {
        return new PMCumulateDialog( 66, 43, 110, 56, 154, 78, getModel() );
    }

    /**
     * Initialisiert ein leeres Model, das noch nicht im Document eingef�gt
     * wurde.
     *
     * @param wm das WidgetModel, das initialisiert werden soll
     * @param pos die linke obere Ecke des Bereiches, den das Widget belegen
     *        soll
     * @param size die Ausdehnung des Widgets
     * Startwert wird auf "0" gesetz
     **/
    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm , pos, size );
        wm.setString( PMWidget.ATTR_START, "0" );
    }

    /**
     *  Zeichnet die Komponente
     **/
    public void paintComponent( Graphics g ) {
//     super.paintComponent( g );
        Graphics2D g2d = (Graphics2D)g;
        int lineWidth = 2;
        Polygon spritze;
        BasicStroke stroke = new BasicStroke( lineWidth );
        g2d.setStroke( stroke );

        int x = (int)lineWidth/2;

        int outerBoxSize = getHeight()-lineWidth-1;
        int xOuterBox = getWidth()-outerBoxSize-(lineWidth-x)-1;
        int yOuterBox = (int)lineWidth/2;

        int yInnerBox = (int)getHeight()/6;
        int innerBoxSize = getHeight()-2*yInnerBox;
        int xInnerBox = (int)xOuterBox+(int)((outerBoxSize-innerBoxSize)/2);

        double realWidth = (double) getWidth();
        double realHeight = (double) getHeight();
        int middleHeight = (int) getHeight()/2;

        spritze = new Polygon( new int[]{ x,
                                          xOuterBox+(int)(0.05*realWidth),
                                          xInnerBox+(int)(0.10*realWidth),
                                          xOuterBox+(int)(0.05*realWidth),
                                          x },
                               new int[]{ middleHeight-(int)(0.22*realHeight),
                                          middleHeight-(int)(0.22*realHeight),
                                          middleHeight,
                                          middleHeight+(int)(0.22*realHeight),
                                          middleHeight+(int)(0.22*realHeight) },
                               5 );

        g2d.setColor( Color.white );
        g2d.fillRect( xOuterBox, yOuterBox, outerBoxSize, outerBoxSize );
        g2d.fillRect( xInnerBox, yInnerBox, innerBoxSize, innerBoxSize );
        g2d.setColor( color );
        g2d.drawRect( xOuterBox, yOuterBox, outerBoxSize, outerBoxSize );
        g2d.drawRect( xInnerBox, yInnerBox, innerBoxSize, innerBoxSize );
        g2d.setColor( Color.white );
        g2d.fillPolygon( spritze );
        g2d.setColor( color );
    	g2d.drawPolygon( spritze );
    }
}    
