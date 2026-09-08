package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import javax.swing.*;
import javax.swing.table.*;
import javax.swing.border.*;


public class TableCellRendererFactory {
    static TableCellRenderer createColorRenderer() {
        return new ColorRenderer( false );
    }
}

class ColorRenderer extends JLabel implements TableCellRenderer {
    Border unselectedBorder = null;
    Border selectedBorder = null;
    boolean isBordered = true;

    public ColorRenderer( boolean isBordered ) {
        super();
        this.isBordered = isBordered;
        setOpaque( true );
    }

    public Component getTableCellRendererComponent( JTable table,
                                                    Object object, 
                                                    boolean isSelected,
                                                    boolean hasFocus,
                                                    int row, int column) {
        Color color = (Color)object;

        setForeground( Color.black );
        setBackground( (Color)color );

        setText( color.getRed()+"/"+color.getGreen()+"/"+color.getBlue() );

        if ( isBordered ) {
            if ( isSelected ) {
                if ( selectedBorder == null ) {
                    selectedBorder = BorderFactory.createMatteBorder( 2, 5,
                                                                      2, 5,
                                          table.getSelectionBackground() );
                }
                setBorder( selectedBorder );
            } else {
                if ( unselectedBorder == null ) {
                    unselectedBorder = BorderFactory.createMatteBorder( 2, 5,
                                                                        2, 5,
                                          table.getBackground() );
                }
                setBorder( unselectedBorder );
            }
        }

        return this;
    }
}
