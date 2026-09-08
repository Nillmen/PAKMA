package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;



/**
 * @version $Revision: 1.17 $
 **/
public class PMConstantWidget extends PMWidget {

    public PMConstantWidget() {
        super();
        setOpaque( false );				
    }

    public PMConstantWidget( WidgetModel model ) {
        super( model );
        setOpaque( false );	
    }
	
    public String getPreferredName () {
    	return "C";
    }
	
    protected void update( Observable o ) {
        super.update( o );
        String toolTip = model.getDisplayName()
            +" := "+model.getString( ATTR_FORMULA );
        if ( toolTip!=getToolTipText() )
            setToolTipText( toolTip );							
    }	

    public Dimension getPreferredSize( int size ) {
        switch ( size ) {
            case 1: return new Dimension( 36, 36 );
            case 2: return new Dimension( 54, 54 );
        }
        return new Dimension( 24, 24 );
    }

    public AbstractDialog getPropertyDialog () {
        return new PMConstantDialog( 24, 24, 40, 40, 56, 56, getModel() );
    } 
    
    public void paintComponent( Graphics g ) {
//    super.paintComponent( g );
        Graphics2D g2d = (Graphics2D)g;
        int lineWidth = 2;
        BasicStroke stroke = new BasicStroke( lineWidth );
        g2d.setStroke( stroke );

        int x = (int)lineWidth/2;
        int width = getWidth()-lineWidth-1;
        int y = x;
        int height = width;
	    
        g2d.setColor( Color.white );
        g2d.fillOval( x, y, width, height );
        g2d.setColor( color );
        g2d.drawOval( x, y, width, height );
    }

    protected void createTerminals() {
        if ( model.get( "out0" )==null )
            model.put( "out0", new Point2D.Double( 1.0, 0.5 ) );
    }
}
