package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.FontMetrics;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.RenderingHints;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
* TextWidget
*
* @author: M. Suleder
*/

public class TextWidget extends BorderWidget {
    public final static String ATTR_TEXT = "text";
    public final static String ATTR_TEXT_SCRIPT = "textterm"; // historisch gewachsen...
    public final static String DEFAULT_FONT_NAME = "Dialog";
    public final static int DEFAULT_FONT_STYLE = Font.PLAIN;
    public final static int DEFAULT_FONT_SIZE = 50;
    Font font = new Font( DEFAULT_FONT_NAME,
                          DEFAULT_FONT_STYLE,
                          DEFAULT_FONT_SIZE );
    String text;
    
    public TextWidget() {
        super();
    }

    public TextWidget( WidgetModel model ) {
        super( model );
    }

    protected void update( Observable o ) {
    	super.update( o );
    	text = getText();
    }

//    public ContextMenu getContextMenu() {
//        ContextMenu m = super.getContextMenu();
//        m.add( LT( "Change text..." ), new DialogTextAction( model ) );
//        return m;
//    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if (pd == null)
            pd = new PropertyDialog(model);
        PropertyDialogSheet s = new TextSheet(pd, LT("Text"));
        pd.addSheet(s, PropertyDialog.FRONT);
        return pd;
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setString( ATTR_TEXT, wm.getName() );
    }

    public void paintWidget( Graphics g ) {
        ((Graphics2D)g).setRenderingHint( RenderingHints.KEY_FRACTIONALMETRICS,
                                          RenderingHints.VALUE_FRACTIONALMETRICS_ON );
        int w = (int) getPaintDimension().getX() - 1;
        int h = (int) getPaintDimension().getY() - 1;
        if ( !g.getFont().equals( font ) )
            g.setFont( font );
        g.setColor( color );
        try {
            g.drawString( text, 0, (int) (0.8 * h) );
        } catch( Exception e ) {
        }
    }

    // In paint() wurde der Font der H�he des aktuellen
    // paint-Rechtecks angepasst.  Nun wird das paintRechteck dem Font
    // angepasst, damit er in H�he und Breite passt.
    public Point2D getPaintDimension() {
    	return getTextDimension( text );
    }

    /**
     * Gibt den Text aus dem model zur�ck und ermittelt gleichzeitig
     * textDimension
     **/
    public String getText() {
        text = model.getString( ATTR_TEXT );
    	return text;
    }

    public Point2D getTextDimension( String s ) {
    	Graphics g = this.getGraphics();
    	if ( !g.getFont().equals( font ) ) g.setFont(font);
    	FontMetrics fm = g.getFontMetrics();
    	double w = fm.stringWidth( s );
	double h = 0.8 * fm.getLineMetrics( s ,g ).getHeight();
	return new Point2D.Double( w, h );
    }
    
    public Font getFont() {
    	return font;
    }

    protected String getFunctionScript( WidgetModel wm )  {
    	if ( wm == null )
            return null;
    	String term = wm.getString( ATTR_TEXT_SCRIPT );
        if ( ( term!=null ) && ( !term.equals("") ) ) {
            String script = new String();
            script += "<" + wm.getName() + ">.";
            script += "setText";
            script += "(" + term + ");";
            return script;
        } else
            return null;
    }
}
