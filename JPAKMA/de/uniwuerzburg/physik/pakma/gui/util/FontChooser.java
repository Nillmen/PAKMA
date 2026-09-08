package de.uniwuerzburg.physik.pakma.gui.util;

import java.awt.*;
import java.awt.event.*;

import javax.swing.*;
import javax.swing.event.*;

public class FontChooser extends JDialog {
    protected AbortAction abortAction = new AbortAction();
    protected OKAction okAction = new OKAction();
    protected JButton btnOK = new JButton( okAction );
    protected JButton btnAbort = new JButton( abortAction );
    protected JLabel labelPreview = new JLabel("AaBbYyZz");
    protected DefaultListModel lFaceModel = new DefaultListModel();
    protected JList lFace = new JList(lFaceModel);
    protected JList lStyle = new JList( new Object[]{"Plain",
                                                     "Bold",
                                                     "Italic",
                                                     "Bold & Italic"} );
    protected JList lSize = new JList(new Object[]{"8", "9", "10",
                                                   "11", "12", "14", 
                                                   "16", "18", "20",
                                                   "22", "24", "26",
                                                   "28", "36", "48",
                                                   "72"} );
    protected MyListSelectionListener listSelectionListener 
        = new MyListSelectionListener();
	
    private Font font;
	
    public FontChooser( Frame owner, String title, boolean modal ) {
        super(owner, title, modal);
        JPanel contentPane = new JPanel(new BorderLayout());
        contentPane.add(createButtons(), BorderLayout.EAST);
        contentPane.add(createControls(), BorderLayout.CENTER);
        setContentPane(contentPane);
        setFont(new Font("Monospaced", java.awt.Font.PLAIN, 18));
    }

    public void show() {
        super.show();
        labelPreview.setFont(font);	
    }

    protected JPanel createButtons() {
        JPanel panel = new JPanel();
        JPanel topPanel = new JPanel();
        GridBagLayout gbl = new GridBagLayout();
        GridBagConstraints c = new GridBagConstraints();
        panel.setLayout(gbl);

        c.fill = GridBagConstraints.HORIZONTAL;
        c.insets = new Insets(5,5,5,5);
        c.gridwidth = GridBagConstraints.REMAINDER;

        gbl.setConstraints(btnOK, c);
        panel.add(btnOK);
        gbl.setConstraints(btnAbort, c);
        panel.add(btnAbort);

        topPanel.add(panel);
        return topPanel;
    }

    protected JPanel createControls() {
        JPanel panel = new JPanel(),
            pCenter = new JPanel(),
            pFace = new JPanel(),
            pStyle = new JPanel(),
            pSize = new JPanel(),
            pPreview = new JPanel();
		
        lFace.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        lStyle.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        lSize.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);

        lFace.setSelectedIndex(0);

        lStyle.setSelectedIndex(0);

        lSize.setSelectedIndex(0);

        lFace.addListSelectionListener(listSelectionListener);
        lStyle.addListSelectionListener(listSelectionListener);
        lSize.addListSelectionListener(listSelectionListener);

        GraphicsEnvironment gEnv = GraphicsEnvironment.getLocalGraphicsEnvironment();
        Font[] envfonts = gEnv.getAllFonts();//gEnv.getAvailableFontFamilyNames();
        for (int i = 0; i < envfonts.length; i++) {
            String font = envfonts[i].getFamily();
            if (! lFaceModel.contains(font)) {
                lFaceModel.addElement(font);			
            }
        }

        panel.setLayout(new BorderLayout());
        panel.add(pCenter, BorderLayout.NORTH);
        panel.add(pPreview, BorderLayout.CENTER);

        GridBagLayout gbl = new GridBagLayout();
        GridBagConstraints c = new GridBagConstraints();
        pCenter.setLayout(gbl);

        c.fill = GridBagConstraints.HORIZONTAL;
        c.insets = new Insets(5,5,5,5);
        // c.gridwidth = GridBagConstraints.REMAINDER;

        gbl.setConstraints(pFace, c);
        pCenter.add(pFace);
        gbl.setConstraints(pStyle, c);
        pCenter.add(pStyle);
        gbl.setConstraints(pSize, c);
        pCenter.add(pSize);

        pFace.setLayout(new BorderLayout());
        pFace.add(new JLabel("Face:"), BorderLayout.NORTH);
        pFace.add(new JScrollPane(lFace), BorderLayout.CENTER);

        pStyle.setLayout(new BorderLayout());
        pStyle.add(new JLabel("Style:"), BorderLayout.NORTH);
        pStyle.add(new JScrollPane(lStyle), BorderLayout.CENTER);

        pSize.setLayout(new BorderLayout());
        pSize.add(new JLabel("Size:"), BorderLayout.NORTH);
        pSize.add(new JScrollPane(lSize), BorderLayout.CENTER);

        pPreview.add(labelPreview);
        return panel;
    }

    protected class MyListSelectionListener implements ListSelectionListener {
        public void valueChanged( ListSelectionEvent e ) {
            if (e.getValueIsAdjusting())
                return;
            String font = (String)lFace.getModel().getElementAt(lFace.getSelectedIndex());
            int style = lStyle.getSelectedIndex();
            String size = (String)lSize.getModel().getElementAt(lSize.getSelectedIndex());
            labelPreview.setFont(new Font(font, style, ( new Integer(size) ).intValue() ));
        }	
    }

    private class AbortAction extends AbstractAction {
        public AbortAction() {
            super("Abort");
            putValue(Action.MNEMONIC_KEY, new Integer(KeyEvent.VK_A));
        }

        public void actionPerformed( ActionEvent e ) {
            hide();
        }	
    }

    private class OKAction extends AbstractAction {
        public OKAction() {
            super("OK");
            putValue(Action.MNEMONIC_KEY, new Integer(KeyEvent.VK_O));
        }

        public void actionPerformed( ActionEvent e ) {
            font = labelPreview.getFont();
            hide();
        }	
    }

    public Font getFont() {
        return font;	
    }

    public void setFont( Font newFont ) {
        font = newFont;
        System.out.println( "setFont - curr: ->" + font.getFamily() + "<-" );
        for(int i = 0; i < lFace.getModel().getSize(); i++) {
            if ( lFace.getModel().getElementAt(i) == font.getFamily()) {
                lFace.setSelectedIndex(i);
                break;
            }
        }
    }
}

