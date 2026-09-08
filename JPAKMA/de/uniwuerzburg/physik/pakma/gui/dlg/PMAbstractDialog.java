package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import javax.swing.*;
import javax.swing.border.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

/**
 *
 * Basis f�r die Dialoge des physikalischen Modells
 *
 **/
abstract public class PMAbstractDialog extends AbstractDialog {
    // Die neue MainPane des Dialogs, in die die Bedienelemente eingef�gt
    // werden k�nnen
    private JPanel mainPane =  new JPanel();

    protected int sWidth;
    protected int sHeight;
    protected int mWidth;
    protected int mHeight;
    protected int lWidth;
    protected int lHeight;

    protected JPanel pSize = new JPanel();

    protected JRadioButton rbSizeSmall  = new JRadioButton( "", true );
    protected JRadioButton rbSizeMedium  = new JRadioButton( "", false );
    protected JRadioButton rbSizeLarge  = new JRadioButton( "", false );

    private ButtonGroup bgSize = new ButtonGroup();

    public PMAbstractDialog( int sWidth, int sHeight,
                             int mWidth, int mHeight,
                             int lWidth, int lHeight,
                             WidgetModel wm ) {
        super( wm );

        this.sWidth = sWidth;
        this.sHeight = sHeight;
        this.mWidth = mWidth;
        this.mHeight = mHeight;
        this.lWidth = lWidth;
        this.lHeight = lHeight;
        String pixel = LT( "pixel" );

        rbSizeSmall.setText( LT( "small" ) + " (" + sWidth +
                             " x " + sHeight + " " + pixel + ") " );
        rbSizeMedium.setText( LT( "medium" ) + " (" + mWidth +
                             " x " + mHeight + " " + pixel + ") " );
        rbSizeLarge.setText( LT( "large" ) + " (" + lWidth +
                            " x " + lHeight + " " + pixel + ") " );

        pSize.setLayout( new FlowLayout( FlowLayout.CENTER, 5, 5 ) );
        pSize.setBorder( new TitledBorder( LT( "Symbol size" ) ) );
        bgSize.add( rbSizeSmall );
        pSize.add( rbSizeSmall );
        bgSize.add( rbSizeMedium );
        pSize.add( rbSizeMedium );
        bgSize.add( rbSizeLarge );
        pSize.add( rbSizeLarge );

        JPanel container = (JPanel)super.getMainPane();
        container.setLayout( new BoxLayout( container, BoxLayout.Y_AXIS ) );
        container.add( mainPane );
        container.add( pSize );
    }

    /**
     * Diese Methode liefert den Container zur�ck, in den die konkreten
     * Dialogelemente eingef�gt werden sollten
     **/
    public Container getMainPane() {
        return mainPane;
    }

    /**
     * Aktualisiert das Widget des Models (Gr��e, Beschriftung)
     **/
    public void widgetUpdate( WidgetModel wm ) {
        Widget w = WidgetFactory.getPrototype( wm );

        int size = wm.getInt( PMWidget.ATTR_SYMBOL_SIZE );
        Dimension d = w.getPreferredSize( size );
        wm.setInt( WidgetModel.ATTR_WIDTH , (int)d.getWidth() );
        wm.setInt( WidgetModel.ATTR_HEIGHT, (int)d.getHeight() );
    }
}
