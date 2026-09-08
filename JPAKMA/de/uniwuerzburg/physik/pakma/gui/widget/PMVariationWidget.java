package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.*;
import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 * @version $Revision: 1.16 $
 **/
public class PMVariationWidget extends PMWidget {

    public PMVariationWidget() {
        super();
        setOpaque( false );				
    }

    public PMVariationWidget( WidgetModel model ) {
        super( model );
        setOpaque( false );	
    }

    public String getPreferredName () {
    	return "V";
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
            case 1: return new Dimension( 95, 36 );
            case 2: return new Dimension( 143, 54 );
        }
        return new Dimension( 63, 24 );
    }

    public AbstractDialog getPropertyDialog () {
        return new PMVariationDialog( 72, 24, 120, 40, 168, 56, getModel() );
    }

    public void paintComponent( Graphics g ) {
   //     super.paintComponent( g );
        Graphics2D g2d = (Graphics2D) g;
        int lineWidth = 2;
        BasicStroke stroke = new BasicStroke( lineWidth );
        g2d.setStroke( stroke );

        int widthFunktionsgroesse = (int)(4.0*(double)getWidth()/7);
		
        int xFG = (int)lineWidth/2;
        int widthFG = widthFunktionsgroesse-lineWidth-1; 
        int yFG = (int)lineWidth/2;
        int heightFG = getHeight()-lineWidth-1;
        int xSegmentLine = (int)((double)widthFG*0.8);		

        int heightDG = (int)(2*(double)getHeight()/3)-lineWidth-1;
        int widthDG = heightDG; 
        int xDG = (int)getWidth()-widthDG-(lineWidth-lineWidth/2);
        int yDG = (int)((getHeight()-heightDG)/2);

        int x1Line1 = xFG+widthFG;
        int x1Line2 = x1Line1;
        int x2Line1 = xDG;
        int x2Line2 = x2Line1;

        int y1Line1 = yDG;
        int y1Line2 = getHeight()-yDG;
        int y2Line1 = getHeight()/2;
        int y2Line2 = y2Line1;

        g2d.setColor( Color.white );
        g2d.fillRect( xFG, yFG, widthFG, heightFG );
        g2d.setColor( color );
        g2d.drawRect( xFG, yFG, widthFG, heightFG );
        g2d.drawLine( xSegmentLine,yFG, xSegmentLine, yFG+heightFG-1 );

        g2d.drawLine( x1Line1, y1Line1, x2Line1, y2Line1 );
        g2d.drawLine( x1Line2, y1Line2, x2Line2, y2Line2 );

        g2d.setColor( Color.white );
        g2d.fillRect( xDG, yDG, widthDG, heightDG );
        g2d.setColor( color );
        g2d.drawRect( xDG, yDG, widthDG, heightDG );
    }

    protected void createTerminals() {
        model.beginTransaction();
        if ( model.get( INPUT_PREFIX+"0" )==null )
            model.put( INPUT_PREFIX+"0", new Point2D.Double( 0.0, 0.5 ) );
        if ( model.get( OUTPUT_PREFIX+"0" )==null )
            model.put( OUTPUT_PREFIX+"0", new Point2D.Double( 1.0, 0.5 ) );
        if ( model.get( OUTPUT_PREFIX+"1" )==null )
            model.put( OUTPUT_PREFIX+"1", new Point2D.Double( 0.3, 0 ) );
        if ( model.get( OUTPUT_PREFIX+"2" )==null )
            model.put( OUTPUT_PREFIX+"2", new Point2D.Double( 0.3, 1 ) );
       model.endTransaction();
    }
}
