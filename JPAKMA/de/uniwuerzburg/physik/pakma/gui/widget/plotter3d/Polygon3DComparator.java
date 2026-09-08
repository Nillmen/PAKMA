package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

import java.util.*;

/**
 * Diese Klasse implementiert das Interface Comparator f�r Polygons
 */
public class Polygon3DComparator implements Comparator
{

/**
 * Methode zum Vergleichen der mittleren Entfernung vom Ursprung zweier Polygon3D-Objekte
 * @param o1, o2 Die beiden zu vergleichenden Objekte
 * @return res;  res = 0 <=> o1 == o2; res = -1 <=> o1
 */
  public int compare(Object o1, Object o2)
  {
    Polygon3D t1 = (Polygon3D)o1;
    Polygon3D t2 = (Polygon3D)o2;

    double  diff = t2.getDepth() - t1.getDepth();

    if (diff == 0) return 0;
    if (diff < 0) return -1;
    else return 1;
  }
}




