// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use openssl::{
    bn::{BigNum, BigNumContext},
    rsa::Rsa,
};

pub fn pem() -> String {
    let p=BigNum::from_hex_str("d95674ae10520f2c3911db6026b0560bcb4905661ed758db2c9873b90b90346dc4d32d5817098a69fa8d6d7514b3f14093557b094157ef717161952a361250ed").unwrap();
    let q=BigNum::from_hex_str("d3083c06a05a7a1b98925fc3a98fdf424eb4fbf129ed86cb8061a2350abc262d9e25daca9088729976640e043a2a92885319470e2e1c9abf4b23eeee3a410c43").unwrap();
    let e = BigNum::from_u32(65537).unwrap();
    let n = &p * &q;
    let mut p1 = p.to_owned().unwrap();
    p1.sub_word(1).unwrap();
    let mut q1 = q.to_owned().unwrap();
    q1.sub_word(1).unwrap();
    let totient = &p1 * &q1;
    let mut ctx = BigNumContext::new().unwrap();
    let mut d = BigNum::new().unwrap();
    d.mod_inverse(&e, &totient, &mut ctx).unwrap();
    let dp = &d % &p1;
    let dq = &d % &q1;
    let mut qi = BigNum::new().unwrap();
    qi.mod_inverse(&q, &p, &mut ctx).unwrap();
    let rsa = Rsa::from_private_components(n, e, d, p, q, dp, dq, qi).unwrap();
    String::from_utf8(rsa.private_key_to_pem().unwrap()).unwrap()
}
