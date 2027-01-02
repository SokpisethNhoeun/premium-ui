'use client';
import React, { forwardRef } from 'react';
import { SharedSelect as Primitive, sharedSelectOwnsTarget } from './primitive';

import css from './styles';

const SharedSelect = forwardRef(function SharedSelect(props,ref){
 return <><style href="premium-ui-shared-select-styles" precedence="medium">{css}</style><Primitive {...props} ref={ref}/></>;
});
export { SharedSelect, sharedSelectOwnsTarget };
export default SharedSelect;
