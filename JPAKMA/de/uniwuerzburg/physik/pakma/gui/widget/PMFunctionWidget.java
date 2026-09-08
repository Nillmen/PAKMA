package de.uniwuerzburg.physik.pakma.gui.widget;


import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
 * @version $Revision: 1.15 $
 **/
public class PMFunctionWidget extends PMWidget {
    double fuellStand = 0;

    public PMFunctionWidget() {
        super();
        setOpaque( false );
    }

    protected void update( Observable o ) {
        super.update( o );
        String toolTip = model.getDisplayName()
            +" := "+model.getString( ATTR_FORMULA );
        if ( toolTip!=getToolTipText() )
            setToolTipText( toolTip );
    }

    public PMFunctionWidget( WidgetModel model ) {
        super( model );
        setOpaque( false );
    }

    public Dimension getPreferredSize( int size ) {
        switch ( size ) {
            case 1: return new Dimension( 54, 36 );
            case 2: return new Dimension( 81, 54 );
        }
        return new Dimension( 36, 24 );
    }

    public String getPreferredName() {
        return "F";
    }

    public AbstractDialog getPropertyDialog() {
        return new PMFunctionDialog( 36, 24, 60, 40, 84, 56, getModel() );
    }

    /**
     *  Zeichnet die Funktionsgr��e
     **/
    public void paintComponent( Graphics g ) {
        Graphics2D g2d = (Graphics2D)g;
        int lineWidth = 2;
        BasicStroke stroke = new BasicStroke( lineWidth );
        g2d.setStroke( stroke );

        double realWidth = (double)getWidth();

        int x = (int)lineWidth/2;
        int width = getWidth()-lineWidth-1;
        int y = (int)lineWidth/2;
        int height = getHeight()-lineWidth-1;
        int xSegmentLine = (int)((double)width*0.8);

        g2d.setColor( Color.white );
        g2d.fillRect( x, y, width, height );
        g2d.setColor( color );
        g2d.drawRect( x, y, width, height );
        g2d.drawLine( xSegmentLine, y, xSegmentLine, y+height-1 );
    }
}
