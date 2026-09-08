//
//  TextAreaWidget.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Mon Nov 17 2003.
//  Copyright (c) 2003 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.awt.geom.Point2D;
import java.util.Observable;
import javax.swing.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

public class TextAreaWidget extends BorderWidget {
    public final static String ATTR_NUMBER_FORMAT = "format";
    public final static String ATTR_HTML = "html";
    public final static String ATTR_ALIGN = "align";
    public final static String ATTR_TEXT = "text";
    public final static String ATTR_TEXT_SCRIPT = ATTR_TEXT+PropertyDialogSheet.SCRIPT_SUFFIX;
    public final static String ATTR_FONT_FAMILY = "fontfamily";
    public final static String ATTR_FONT_SIZE = "fontsize";
    public final static String ATTR_FONT_STYLE = "fontstyle";
    private final static String DEF_FONT_NAME = null;
    private final static int DEF_FONT_STYLE = Font.PLAIN;
    private final static int DEF_FONT_SIZE = 12;
    private static Font defaultFont = new Font( null,
                                                DEF_FONT_STYLE,
                                                DEF_FONT_SIZE );
    private Font font = defaultFont;
    private String fontName = defaultFont.getFamily();
    private int fontSize = DEF_FONT_SIZE;
    private int fontStyle = DEF_FONT_STYLE;
    private boolean html = false; 
    private int align = 0; 
    private String text = "";
    private JLabel label = null;
    
    public TextAreaWidget() {
        super();
    }
    
    public TextAreaWidget( WidgetModel model ) {
        super( model );
    }
    
    protected void update( Observable o ) {
        Color _color = color;
        super.update( o );
        boolean _html = model.getBoolean( ATTR_HTML, false );
        int _align = model.getInt( ATTR_ALIGN );
        String _text = model.getString( ATTR_TEXT );
        setText( _text, _html, _align );
        if ( label!=null && _color!=color )
            label.setForeground( color );
        String _font = model.getString( ATTR_FONT_FAMILY, ATTR_FONT_FAMILY );
        int _fontsize = model.getInt( ATTR_FONT_SIZE, DEF_FONT_SIZE );
        int _fontstyle = model.getInt( ATTR_FONT_STYLE, DEF_FONT_STYLE );
        if ( _font!=fontName || _fontsize!=fontSize || _fontstyle!=fontStyle ) {
            fontName = _font;
            fontSize = _fontsize;
            fontStyle = _fontstyle;
            font = new Font( fontName, fontStyle, fontSize );
            if ( label!=null )
                label.setFont( font );
        }
    }
    
    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if (pd == null)
            pd = new PropertyDialog(model);
        pd.addSheet( new TextAreaSheet( pd, LT( "Text" ) ), PropertyDialog.FRONT );
        return pd;
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setString( ATTR_TEXT, wm.getName() );
        wm.setColor( WidgetModel.ATTR_COLOR, Color.black );
    }

    public void setBounds( int x, int y, int w, int h ) {
        super.setBounds( x, y, w, h );
        if ( label!=null ) {
            label.setBounds( 0, 0, w, h );
            label.revalidate();
        }
    }

    public void setDesignMode( boolean design ) {
        boolean old = isDesignMode();
        super.setDesignMode( design );
        if ( old!=design )
            repaint();
    }
    
    protected void setText( String text, boolean html, int align ) {
        if ( html==this.html && align==this.align && text==this.text )
            return;

        if ( label==null ) {
            label = new JLabel();
            add( label );
            label.setForeground( color );
            label.setVerticalAlignment( JLabel.TOP );
            setBounds( getBounds() );
        }
        String old = label.getText();
        String pre = "";
        String post = "";
        int halign = JLabel.LEFT;
        if ( html ) {
            pre = "<html>";
            switch ( align ) {
                case 1:
                    pre += "<div align=center>";
                    post = "</div>";
                    halign = JLabel.CENTER;
                    break;
                case 2:
                    pre += "<div align=right>";
                    post = "</div>";
                    halign = JLabel.RIGHT;
                    break;
            }
        }
        label.setHorizontalAlignment( halign );
        String str = pre+text+post;
        if ( str.equals( old ) )
            return;
        label.setText( str );
        this.text = text;
        this.html = html;
        this.align = align;
    }
    
    public void paintWidget( Graphics g ) {
        super.paintWidget( g );
        if ( isDesignMode() ) {
            Point2D dim = getPaintDimension();
            int w = (int)dim.getX() - 1;
            int h = (int)dim.getY() - 1;
            g.setColor( Color.gray );
            g.drawRect( 0, 0, w-1, h-1 );
        }
    }
    
    protected String getFunctionScript( WidgetModel wm )  {
        String script = null;
        if ( wm!=null ) {
            script = wm.getString( ATTR_TEXT_SCRIPT, null );
            if ( script!=null ) {
                String format = wm.getString( ATTR_NUMBER_FORMAT, null );
                if ( format!=null ) {
                    script = "format( \""+format+"\", "+script+" )";
                }
                script = "<" + wm.getName() + ">.setText( "+script+" );";
            }
        }
        return script;
    }
}
